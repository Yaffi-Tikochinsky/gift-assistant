"""The frozen gift catalog, hard-constraint rules, and the search_catalog tool."""

import json
import random
from pathlib import Path
from typing import Annotated

from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState

CATALOG_PATH = Path(__file__).parent / "data" / "catalog.json"  # built by tools/build_catalog.py
MAX_RESULTS = 10

CATALOG = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
BY_ID = {p["id"]: p for p in CATALOG}
CATEGORIES = sorted({p["category"] for p in CATALOG})
TAGS = sorted({t for p in CATALOG for t in p["tags"]})

# Closed constraint vocabulary (docs/DESIGN.md, data model decision 1): code -> "this product breaks it".
CONSTRAINT_RULES = {
    "nut_allergy": lambda p: "contains_nuts" in p["attributes"],
    "dairy_free": lambda p: "contains_dairy" in p["attributes"],
    "kosher": lambda p: p["category"] == "food" and "kosher" not in p["attributes"],
    "vegan": lambda p: p["category"] == "food" and "vegan" not in p["attributes"],
}


def violations(product, constraint_codes, age):
    """Hard constraints this product breaks (empty list = allowed). Age None: safety age is not checked."""
    unknown = [c for c in constraint_codes if c not in CONSTRAINT_RULES]
    if unknown:
        raise ValueError(f"constraint codes outside the vocabulary: {unknown}")
    broken = [c for c in constraint_codes if CONSTRAINT_RULES[c](product)]
    if age is not None and product["min_safe_age"] > age:
        broken.append(f"min_safe_age {product['min_safe_age']} > age {age}")
    return broken


def constraint_codes(recipient, learned_facts=()):
    """Stored constraints, plus constraints stated in this conversation (they apply right away).
    A stated constraint outside the vocabulary cannot be checked in code; it is saved as unchecked."""
    stored = [fact["value"] for fact in recipient["constraints"]]
    stated = [f["value"] for f in learned_facts if f["kind"] == "constraint" and f["value"] in CONSTRAINT_RULES]
    return stored + stated


def filter_catalog(catalog, category=None, tags=None, max_price=None):
    """Plain filtering, separate from the tool so it can be tested without a model."""
    results = []
    for product in catalog:
        if category and product["category"] != category:
            continue
        if tags and not set(tags) & set(product["tags"]):
            continue
        if max_price is not None and product["price_ils"] > max_price:
            continue
        results.append(product)
    return results


def rank(products, tags, rng):
    """Most matching tags first; ties are shuffled, so a re-run can show other products.

    rng is a random.Random: seeded in evaluation (reproducible), unseeded in normal use.
    """
    wanted = set(tags or [])
    return sorted(products, key=lambda p: (-len(wanted & set(p["tags"])), rng.random()))


@tool(
    description=(
        "Search the gift catalog. All arguments are optional filters. "
        f"category: one of {CATEGORIES}. "
        f"tags: any of {TAGS} (a product matches if it has at least one; "
        "products matching more tags come first). "
        "max_price: in ILS. Products that break the recipient's hard constraints are never returned."
    )
)
def search_catalog(
    config: RunnableConfig,
    recipient: Annotated[dict, InjectedState("recipient")],
    recipient_age: Annotated[int | None, InjectedState("recipient_age")],
    learned_facts: Annotated[list, InjectedState("learned_facts")],
    shown_ids: Annotated[list, InjectedState("shown_ids")],
    category: str | None = None,
    tags: list[str] | None = None,
    max_price: float | None = None,
):
    # config and the State values (recipient, age, stated facts, shown ids) are injected and hidden
    # from the model. The model cannot pass or drop the constraints: they come from the State.
    # The optional seed: config={"configurable": {"catalog_seed": 42}}.

    # An unknown value is reported back to the model (visible in the trace),
    # so it can correct the call instead of silently getting zero results.
    if category and category not in CATEGORIES:
        return f"Unknown category '{category}'. Valid: {CATEGORIES}"
    unknown_tags = [t for t in (tags or []) if t not in TAGS]
    if unknown_tags:
        return f"Unknown tags {unknown_tags}. Valid: {TAGS}"

    codes = constraint_codes(recipient, learned_facts)
    allowed = [
        p for p in filter_catalog(CATALOG, category, tags, max_price)
        if not violations(p, codes, recipient_age) and p["id"] not in shown_ids  # shown: user asked for something else
    ]
    seed = config.get("configurable", {}).get("catalog_seed")
    found = rank(allowed, tags, random.Random(seed))
    fields = ["id", "name", "description", "price_ils", "category", "tags", "age_range", "delivery_days"]
    # Always a JSON string: a returned Python list reaches the ToolMessage as-is when it is
    # empty ([]), so the message content would sometimes be a list and sometimes text.
    return json.dumps([{k: p[k] for k in fields} for p in found[:MAX_RESULTS]], ensure_ascii=False)
