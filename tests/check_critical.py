"""Offline checks for critical fields, budget from history, birthdays, and the questions interrupt
(no model calls, no network)."""

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.store.memory import InMemoryStore
from langgraph.types import Command

from critical import DEFAULT_BUDGET, fill_defaults, history_budget, next_birthday, resolve_fields
from graph import Context, State, ask, check_missing, route_after_check
from memory import gift_history, seed_demo

TODAY = date(2026, 11, 25)
store = InMemoryStore()
seed_demo(store, "demo")
dani = store.get(("demo", "recipients"), "r_dani_brother").value
friend = store.get(("demo", "recipients"), "r_dani_friend").value


def request(**kw):
    base = {"occasion": None, "event_date": None, "budget_max": None, "style": None, "new_facts": [], "just_suggest": False}
    return {**base, **kw}


# --- birthday (code) ---
assert next_birthday(dani, TODAY) == date(2027, 4, 12)
assert next_birthday(dani, date(2026, 4, 12)) == date(2026, 4, 12), "today counts"
assert next_birthday({"birth_date": "2000-02-29", "hebrew_calendar": False}, date(2026, 3, 1)) == date(2027, 2, 28)
assert next_birthday({**dani, "hebrew_calendar": True}, TODAY) is None, "Hebrew calendar: ask"
assert next_birthday(friend, TODAY) is None, "only birth year known"

# --- budget: median, cancelled ignored ---
dani_gifts = gift_history(store, "demo", recipient_id="r_dani_brother")
assert len(dani_gifts) == 3
assert history_budget(dani_gifts) == 250, "median of 150, 250, 450"
assert history_budget(dani_gifts + [{"amount": 9999, "status": "cancelled"}]) == 250
assert history_budget([]) is None

# --- resolve_fields: sources in order ---
values, missing = resolve_fields(request(occasion="birthday"), dani, dani_gifts, [], TODAY)
assert missing == []
assert values["event_date"] == {"value": "2027-04-12", "source": "computed:birth_date"}
assert values["budget"] == {"value": 250, "source": "history:recipient"}

values, _ = resolve_fields(request(occasion="birthday", budget_max=300), dani, dani_gifts, [], TODAY)
assert values["budget"]["source"] == "message", "the message wins over history"

holiday_gifts = gift_history(store, "demo", occasion="holiday")
values, missing = resolve_fields(request(occasion="holiday", event_date="2026-12-14"), friend, [], holiday_gifts, TODAY)
assert values["budget"] == {"value": 110, "source": "history:occasion"} and missing == []

new = {"interests": [], "owns": [], "dislikes": [], "sizes": []}
_, missing = resolve_fields(request(), new, [], [], TODAY)
assert missing == ["occasion", "event_date", "budget", "about"]
_, missing = resolve_fields(request(style="experience"), new, [], [], TODAY)
assert "about" not in missing, "a style is enough"
_, missing = resolve_fields(request(new_facts=["loves chess"]), new, [], [], TODAY)
assert "about" not in missing, "a stated fact is enough"

filled = fill_defaults({}, ["budget", "about"])
assert filled["budget"] == {"value": DEFAULT_BUDGET, "source": "default"}

# --- check_missing + ask inside a small graph (ask -> END instead of extract) ---
builder = StateGraph(State, context_schema=Context)
builder.add_node("check_missing", check_missing)
builder.add_node("ask", ask)
builder.add_edge(START, "check_missing")
builder.add_conditional_edges("check_missing", route_after_check, {"ask": "ask", "write_header": END})
builder.add_edge("ask", END)
g = builder.compile(checkpointer=InMemorySaver(), store=store)
ctx = Context(user_id="demo", today=TODAY)
new_recipient = {"recipient_id": "tmp_x", **new}


def start(req, thread, asked=False, recipient=new_recipient, is_new=True):
    cfg = {"configurable": {"thread_id": thread}}
    state = {"messages": [], "request": req, "recipient": recipient, "recipient_is_new": is_new,
             "learned_facts": [], "questions_asked": asked}
    return g.invoke(state, cfg, context=ctx), cfg


# missing fields -> one questions interrupt with all of them
r, cfg = start(request(), "t1")
payload = r["__interrupt__"][0].value
assert payload["kind"] == "questions"
assert [q["field"] for q in payload["questions"]] == ["occasion", "event_date", "budget", "about"]
r = g.invoke(Command(resume={"answers": {"occasion": "יום הולדת", "budget": "עד 200", "event_date": "", "about": ""}}), cfg, context=ctx)
assert r["questions_asked"] is True
assert r["messages"][-1].type == "human" and "עד 200" in r["messages"][-1].content
assert "event_date" not in r["messages"][-1].content and "מתי" not in r["messages"][-1].content, "skipped answers are not sent"

# after one round: no second round, defaults are filled
r, _ = start(request(), "t2", asked=True)
assert "__interrupt__" not in r and r["missing"] == []
assert r["fields"]["budget"]["source"] == "default"

# "just suggest": no questions at all
r, _ = start(request(just_suggest=True), "t3")
assert "__interrupt__" not in r and r["fields"]["occasion"]["source"] == "default"

# nothing missing: no questions
r, _ = start(request(occasion="birthday"), "t4", recipient=dani, is_new=False)
assert "__interrupt__" not in r and r["missing"] == []

# answer for a field that was not asked: visible error
r, cfg = start(request(), "t5")
try:
    g.invoke(Command(resume={"answers": {"color": "red"}}), cfg, context=ctx)
    raise AssertionError("expected ValueError")
except ValueError as e:
    assert "not asked" in str(e)

print("check_critical: all passed")
