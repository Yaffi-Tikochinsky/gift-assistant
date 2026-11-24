"""Offline checks for recipient matching, age and resolve_recipient (no model calls, no network)."""

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.store.memory import InMemoryStore
from langgraph.types import Command

from graph import Context, State, resolve_recipient
from memory import age, find_candidates, seed_demo

store = InMemoryStore()
seed_demo(store, "demo")
ids = lambda profiles: {p["recipient_id"] for p in profiles}

# --- matching (code) ---
assert ids(find_candidates(store, "demo", name="דני")) == {"r_dani_brother", "r_dani_friend"}
assert ids(find_candidates(store, "demo", name="דני", relation="brother")) == {"r_dani_brother"}
assert ids(find_candidates(store, "demo", name="איציק")) == {"r_yitzhak"}, "alias"
assert ids(find_candidates(store, "demo", relation="brother")) == {"r_dani_brother"}
# relation that matches none of the name matches does not erase them
assert ids(find_candidates(store, "demo", name="דני", relation="colleague")) == {"r_dani_brother", "r_dani_friend"}
assert find_candidates(store, "demo", name="משה") == []
assert find_candidates(store, "other_user", name="דני") == [], "Store is split by user"

# --- age (code) ---
profile = {"birth_date": "1996-04-12", "birth_year": None}
assert age(profile, date(2026, 4, 11)) == (29, False)
assert age(profile, date(2026, 4, 12)) == (30, False)
assert age({"birth_date": None, "birth_year": 2008}, date(2026, 11, 24)) == (18, True)
assert age({"birth_date": None, "birth_year": None}, date(2026, 11, 24)) == (None, False)

# --- resolve_recipient node, inside a one-node graph ---
builder = StateGraph(State, context_schema=Context)
builder.add_node("resolve_recipient", resolve_recipient)
builder.add_edge(START, "resolve_recipient")
builder.add_edge("resolve_recipient", END)
g = builder.compile(checkpointer=InMemorySaver(), store=store)
ctx = Context(user_id="demo", today=date(2026, 11, 24))


def run(mention, thread):
    cfg = {"configurable": {"thread_id": thread}}
    return g.invoke({"messages": [], "mention": mention}, cfg, context=ctx), cfg


# one match -> known, no interrupt
r, _ = run({"name": "איציק", "relation": None, "phrasing": "known"}, "t1")
assert r["recipient"]["recipient_id"] == "r_yitzhak" and r["recipient_is_new"] is False

# two matches -> clarify interrupt, then resume with a choice
r, cfg = run({"name": "דני", "relation": None, "phrasing": "known"}, "t2")
payload = r["__interrupt__"][0].value
assert payload["kind"] == "clarify" and len(payload["options"]) == 2
r = g.invoke(Command(resume={"recipient_id": "r_dani_friend"}), cfg, context=ctx)
assert r["recipient"]["recipient_id"] == "r_dani_friend"

# resume with "none of these" -> temporary recipient
r, cfg = run({"name": "דני", "relation": None, "phrasing": "known"}, "t3")
r = g.invoke(Command(resume={"recipient_id": None}), cfg, context=ctx)
assert r["recipient_is_new"] and r["recipient"]["recipient_id"].startswith("tmp_")

# introduced as new, with a strong match (same name and relation) -> new, match mentioned
r, _ = run({"name": "דני", "relation": "friend", "phrasing": "new"}, "t4")
assert r["recipient_is_new"] and r["similar_recipient"] == "דני (חבר מהכיתה)"

# unknown name -> new, nothing similar
r, _ = run({"name": "משה", "relation": "friend", "phrasing": "known"}, "t5")
assert r["recipient_is_new"] and r["similar_recipient"] is None

# invalid resume value is a visible error, not a silent fallback
r, cfg = run({"name": "דני", "relation": None, "phrasing": "known"}, "t6")
try:
    g.invoke(Command(resume={"recipient_id": "r_nobody"}), cfg, context=ctx)
    raise AssertionError("expected ValueError")
except ValueError as e:
    assert "not one of the options" in str(e)

print("check_recipients: all passed")
