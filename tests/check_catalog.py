"""Offline checks for catalog filtering and the search_catalog tool (no model, no network)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from catalog import CATALOG, filter_catalog, search_catalog

ids = lambda products: {p["id"] for p in products}

assert len(CATALOG) == 15, len(CATALOG)
assert len(ids(CATALOG)) == len(CATALOG), "duplicate ids"

assert ids(filter_catalog(CATALOG, category="books")) == {"p008", "p009"}
assert ids(filter_catalog(CATALOG, tags=["coffee"])) == {"p005", "p014"}
assert ids(filter_catalog(CATALOG, tags=["coffee"], max_price=300)) == {"p005"}
assert all(p["price_ils"] <= 100 for p in filter_catalog(CATALOG, max_price=100))

result = search_catalog.invoke({"category": "books"})
assert {p["id"] for p in result} == {"p008", "p009"}
assert "Unknown category" in search_catalog.invoke({"category": "cars"})
assert "Unknown tags" in search_catalog.invoke({"tags": ["coffee", "golf"]})

# config is injected by LangChain and must not be visible to the model
visible = search_catalog.tool_call_schema.model_json_schema()["properties"]
assert set(visible) == {"category", "tags", "max_price"}, visible

# ranking: p005 has both tags, so it comes first whatever the seed
for seed in range(5):
    first = search_catalog.invoke({"tags": ["hiking", "coffee"]}, config={"configurable": {"catalog_seed": seed}})[0]
    assert first["id"] == "p005", (seed, first["id"])

# same seed -> same order (reproducible evaluation); different seeds -> ties reshuffled
order = lambda seed: [p["id"] for p in search_catalog.invoke({"max_price": 200}, config={"configurable": {"catalog_seed": seed}})]
assert order(7) == order(7)
assert len({tuple(order(s)) for s in range(10)}) > 1, "seeds do not change the order of ties"

# no seed -> random each call
assert len({tuple(p["id"] for p in search_catalog.invoke({"max_price": 200})) for _ in range(10)}) > 1

print("check_catalog: all passed")
