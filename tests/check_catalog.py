"""Offline checks for catalog filtering, hard constraints and the search_catalog tool (no model, no network)."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from catalog import BY_ID, CATALOG, filter_catalog, search_catalog, violations

ids = lambda products: {p["id"] for p in products}
NO_CONSTRAINTS = {"constraints": []}


def search(args, recipient=NO_CONSTRAINTS, age=30, seed=None, learned=(), shown=()):
    """Call the tool the way ToolNode does: injected State values are passed in the input."""
    config = {"configurable": {"catalog_seed": seed}} if seed is not None else {}
    injected = {"recipient": recipient, "recipient_age": age, "learned_facts": list(learned), "shown_ids": list(shown)}
    result = search_catalog.invoke({**args, **injected}, config=config)
    assert isinstance(result, str), "the tool always returns text"
    return json.loads(result) if result.startswith("[") else result


assert len(CATALOG) == 15, len(CATALOG)
assert len(ids(CATALOG)) == len(CATALOG), "duplicate ids"

assert ids(filter_catalog(CATALOG, category="books")) == {"p008", "p009"}
assert ids(filter_catalog(CATALOG, tags=["coffee"])) == {"p005", "p014"}
assert ids(filter_catalog(CATALOG, tags=["coffee"], max_price=300)) == {"p005"}
assert all(p["price_ils"] <= 100 for p in filter_catalog(CATALOG, max_price=100))

assert {p["id"] for p in search({"category": "books"})} == {"p008", "p009"}
assert "Unknown category" in search({"category": "cars"})
assert "Unknown tags" in search({"tags": ["coffee", "golf"]})

# injected arguments (config, recipient, recipient_age) must not be visible to the model
visible = search_catalog.tool_call_schema.model_json_schema()["properties"]
assert set(visible) == {"category", "tags", "max_price"}, visible

# --- hard constraints (code) ---
chocolate = BY_ID["p006"]  # kosher, contains nuts and dairy
assert violations(chocolate, ["nut_allergy"], 30) == ["nut_allergy"]
assert violations(chocolate, ["kosher"], 30) == []
assert violations(BY_ID["p007"], ["vegan", "kosher", "nut_allergy"], 30) == []
assert violations(BY_ID["p010"], [], 6) == ["min_safe_age 8 > age 6"]
assert violations(BY_ID["p010"], [], None) == [], "unknown age: safety age not checked"
try:
    violations(chocolate, ["no_pink"], 30)
    raise AssertionError("expected ValueError")
except ValueError:
    pass

# ...and enforced inside the tool, from the State
nut_allergic = {"constraints": [{"value": "nut_allergy", "learned_at": "2024-09-01", "source": "user"}]}
assert "p006" in ids(search({"category": "food"}))
assert "p006" not in ids(search({"category": "food"}, recipient=nut_allergic))
assert "p010" not in ids(search({"category": "toys"}, age=6))
assert search({"category": "toys"}, age=6) == [], "empty result is still JSON text, decoded to []"
# a constraint stated in this conversation applies right away; one outside the vocabulary is not checked
stated = [{"kind": "constraint", "value": "nut_allergy"}, {"kind": "constraint", "value": "no pink"}]
assert "p006" not in ids(search({"category": "food"}, learned=stated))
# products already shown are not returned again
assert "p006" not in ids(search({"category": "food"}, shown=["p006"]))

# --- ranking and seeded shuffle ---
for seed in range(5):
    assert search({"tags": ["hiking", "coffee"]}, seed=seed)[0]["id"] == "p005", seed

order = lambda seed: [p["id"] for p in search({"max_price": 200}, seed=seed)]
assert order(7) == order(7)
assert len({tuple(order(s)) for s in range(10)}) > 1, "seeds do not change the order of ties"
assert len({tuple(p["id"] for p in search({"max_price": 200})) for _ in range(10)}) > 1, "no seed -> random"

print("check_catalog: all passed")
