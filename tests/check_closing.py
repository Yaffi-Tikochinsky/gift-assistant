"""Offline checks for present (feedback interrupt), the closing gate and save (no network).
The intent classifier is replaced by a stub."""

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.store.memory import InMemoryStore
from langgraph.types import Command

import graph
from graph import Context, Intent, State, closing_gate, present, route_after_gate, route_after_present, save
from memory import gift_history, seed_demo

TODAY = date(2026, 11, 25)
store = InMemoryStore()
seed_demo(store, "demo")
dani = store.get(("demo", "recipients"), "r_dani_brother").value


class StubClassifier:
    """'קניתי' (I bought) -> close, anything else -> feedback."""
    def invoke(self, messages):
        return Intent(intent="close" if "קניתי" in messages[-1][1] else "feedback")


graph.intent_classifier = StubClassifier()

builder = StateGraph(State, context_schema=Context)
builder.add_node("present", present)
builder.add_node("closing_gate", closing_gate)
builder.add_node("save", save)
builder.add_edge(START, "present")
builder.add_conditional_edges("present", route_after_present, {"suggest": END, "closing_gate": "closing_gate"})
builder.add_conditional_edges("closing_gate", route_after_gate, ["present", "save"])
builder.add_edge("save", END)
g = builder.compile(checkpointer=InMemorySaver(), store=store)
ctx = Context(user_id="demo", today=TODAY)

CARDS = [{"catalog_id": "p004", "name": "תרמיל", "price_ils": 220, "reason": "r", "warnings": []},
         {"catalog_id": "p002", "name": "רמקול", "price_ils": 180, "reason": "r", "warnings": []}]
FACTS = [{"kind": "interests", "value": "צילום", "learned_at": "2026-11-25", "source": "user"},
         {"kind": "constraint", "value": "nut_allergy", "learned_at": "2026-11-25", "source": "user"},
         {"kind": "constraint", "value": "לא אוכל סוכר", "learned_at": "2026-11-25", "source": "user"}]


def start(thread, recipient=dani, is_new=False):
    cfg = {"configurable": {"thread_id": thread}}
    state = {"messages": [], "header": "h", "cards": CARDS, "critic_issues": [], "recipient": recipient,
             "recipient_is_new": is_new, "learned_facts": FACTS, "shown_ids": [], "feedback": [], "round_start": 0,
             "fields": {"occasion": {"value": "birthday", "source": "message"},
                        "event_date": {"value": "2027-04-12", "source": "computed:birth_date"},
                        "budget": {"value": 250, "source": "history:recipient"}}}
    r = g.invoke(state, cfg, context=ctx)
    assert r["__interrupt__"][0].value["kind"] == "feedback"
    return r, cfg


resume = lambda value, cfg: g.invoke(Command(resume=value), cfg, context=ctx)
payload = lambda r: r["__interrupt__"][0].value

# feedback payload shows assumptions (fields whose source is not the message)
r, cfg = start("t0")
assert [a["field"] for a in payload(r)["assumptions"]] == ["event_date", "budget"]

# feedback text -> new round: shown products recorded, cards cleared, goes to suggest
r = resume({"close": False, "text": "פחות טכנולוגי"}, cfg)
assert "__interrupt__" not in r and r["closing"] is False
assert r["shown_ids"] == ["p004", "p002"] and r["cards"] == [] and r["feedback"] == ["פחות טכנולוגי"]
assert r["round_start"] == 0 and r["messages"][0].content == "פחות טכנולוגי"

# close button -> gate without confirmation; choose card 1, approve facts 0, 1, 2 -> saved
gifts_before = len(gift_history(store, "demo", recipient_id="r_dani_brother"))
r, cfg = start("t1")
r = resume({"close": True}, cfg)
assert payload(r)["kind"] == "closing" and payload(r)["confirm"] is None
assert [f["value"] for f in payload(r)["facts"]] == ["צילום", "nut_allergy", "לא אוכל סוכר"]
r = resume({"choice": "card", "catalog_id": "p004", "approved_facts": [0, 1, 2]}, cfg)
saved = store.get(("demo", "recipients"), "r_dani_brother").value
assert "צילום" in [f["value"] for f in saved["interests"]]
assert "nut_allergy" in [f["value"] for f in saved["constraints"]]
assert "לא אוכל סוכר" in [f["value"] for f in saved["unchecked_constraints"]], "outside the vocabulary"
gift = r["saved"]["gift"]
assert gift["catalog_id"] == "p004" and gift["status"] == "planned" and gift["amount"] == 220
assert gift["date"] == "2027-04-12" and gift["relation_at_time"] == "brother"
assert len(gift_history(store, "demo", recipient_id="r_dani_brother")) == gifts_before + 1

# closing inferred from text -> the gate asks to confirm; "continue" goes back to present
r, cfg = start("t2")
r = resume({"close": False, "text": "קניתי משהו בחנות ליד הבית"}, cfg)
assert payload(r)["kind"] == "closing" and payload(r)["confirm"]
r = resume({"choice": "continue"}, cfg)
assert payload(r)["kind"] == "feedback", "back to the suggestions, nothing saved"

# new recipient not saved -> nothing is written about them
before = len(store.search(("demo", "recipients"), limit=1000))
temp = {**dani, "recipient_id": "tmp_1", "label": "משה"}
r, cfg = start("t3", recipient=temp, is_new=True)
r = resume({"close": True}, cfg)
assert payload(r)["new_recipient"] and payload(r)["suggested_label"] == "משה"
r = resume({"choice": "other", "other_item": "ספר", "other_amount": 80, "approved_facts": [0], "save_recipient": False}, cfg)
assert r["saved"] == {"recipient_id": None, "facts": [], "gift": None}
assert len(store.search(("demo", "recipients"), limit=1000)) == before

# new recipient saved with a label -> permanent id, gift record points to it
r, cfg = start("t4", recipient=temp, is_new=True)
resume({"close": True}, cfg)
r = resume({"choice": "other", "other_item": "ספר", "other_amount": 80, "approved_facts": [],
            "save_recipient": True, "label": "משה (שכן)"}, cfg)
new_id = r["saved"]["recipient_id"]
assert new_id.startswith("r_") and store.get(("demo", "recipients"), new_id).value["label"] == "משה (שכן)"
assert r["saved"]["gift"]["recipient_id"] == new_id and r["saved"]["gift"]["catalog_id"] is None

# invalid answers are visible errors
for bad in [{"choice": "card", "catalog_id": "p999"}, {"choice": "other"}, {"choice": "none", "approved_facts": [7]}]:
    r, cfg = start(f"bad{bad['choice']}")
    resume({"close": True}, cfg)
    try:
        resume(bad, cfg)
        raise AssertionError(f"expected ValueError for {bad}")
    except ValueError:
        pass

print("check_closing: all passed")
