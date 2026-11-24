"""The frozen gift catalog and the search_catalog tool."""

import json
import random
from pathlib import Path

from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool

CATALOG_PATH = Path(__file__).parent / "data" / "catalog_sample.json"
MAX_RESULTS = 10

CATALOG = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
CATEGORIES = sorted({p["category"] for p in CATALOG})
TAGS = sorted({t for p in CATALOG for t in p["tags"]})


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
        "max_price: in ILS."
    )
)
def search_catalog(
    config: RunnableConfig,
    category: str | None = None,
    tags: list[str] | None = None,
    max_price: float | None = None,
):
    # `config` is injected by LangChain (hidden from the model). It carries the
    # optional seed: config={"configurable": {"catalog_seed": 42}}.

    # An unknown value is reported back to the model (visible in the trace),
    # so it can correct the call instead of silently getting zero results.
    if category and category not in CATEGORIES:
        return f"Unknown category '{category}'. Valid: {CATEGORIES}"
    unknown_tags = [t for t in (tags or []) if t not in TAGS]
    if unknown_tags:
        return f"Unknown tags {unknown_tags}. Valid: {TAGS}"

    seed = config.get("configurable", {}).get("catalog_seed")
    found = rank(filter_catalog(CATALOG, category, tags, max_price), tags, random.Random(seed))
    fields = ["id", "name", "description", "price_ils", "category", "tags", "age_range", "delivery_days"]
    return [{k: p[k] for k in fields} for p in found[:MAX_RESULTS]]
