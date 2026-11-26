"""Offline checks for the critic (no network). The model-judge is replaced by a stub,
so these checks cover the code part of the critic and the loop routing."""

import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from langchain_core.messages import AIMessage, ToolMessage
from langgraph.graph import END, START, StateGraph
from langgraph.store.memory import InMemoryStore

import graph
from catalog import BY_ID
from graph import CARDS, MAX_REVISIONS, Context, State, critic, route_after_critic
from memory import seed_demo

TODAY = date(2026, 11, 25)
store = InMemoryStore()
seed_demo(store, "demo")
dani = store.get(("demo", "recipients"), "r_dani_brother").value    # was given p001
friend = store.get(("demo", "recipients"), "r_dani_friend").value   # nut_allergy

# Stub judge: claims about "loves music" are unsupported; everything else is fine.
judged = []


def stub_judge(candidates, facts):
    judged.extend(s.catalog_id for s, _ in candidates)
    return {s.catalog_id: (["loves music"] if "מוזיקה" in s.reason else []) for s, _ in candidates}


graph.unsupported_claims = stub_judge

builder = StateGraph(State, context_schema=Context)
builder.add_node("critic", critic)
builder.add_edge(START, "critic")
builder.add_edge("critic", END)
g = builder.compile(store=store)
ctx = Context(user_id="demo", today=TODAY)


def run(recipient, searched, submitted, cards=(), event_date=None, budget=300, revision=0, is_new=False):
    search_result = ToolMessage(json.dumps([{"id": i} for i in searched]), tool_call_id="s1", name="search_catalog")
    submit = AIMessage("", tool_calls=[{"name": "SubmitSuggestions", "id": "c1", "args": {
        "suggestions": [{"catalog_id": i, "reason": r} for i, r in submitted]}}])
    state = {
        "messages": [search_result, submit], "recipient": recipient, "recipient_is_new": is_new,
        "recipient_age": 30, "cards": list(cards), "revision_count": revision,
        "fields": {"event_date": {"value": event_date, "source": "message"}, "budget": {"value": budget, "source": "message"}},
        "request": {"style": None}, "learned_facts": [],
    }
    return g.invoke(state, context=ctx)


problems = lambda r: {i["catalog_id"]: i["problem"] for i in r["critic_issues"]}

# invented product, constraint, repeat, unsupported claim; one good suggestion
r = run(friend, searched=["p004", "p006", "p002"], submitted=[
    ("p999", "x"),                       # not in the catalog
    ("p003", "x"),                       # in the catalog but never returned by a search
    ("p006", "שוקולד"),                  # friend has nut_allergy
    ("p002", "כי הוא אוהב מוזיקה"),       # stub judge: unsupported
    ("p004", "תרמיל לטיולים"),            # fine
])
p = problems(r)
assert "not a product returned" in p["p999"] and "not a product returned" in p["p003"]
assert "nut_allergy" in p["p006"]
assert "unsupported claims" in p["p002"]
assert [c["catalog_id"] for c in r["cards"]] == ["p004"]
assert set(judged) == {"p002", "p004"}, "only products that passed the code checks reach the judge"
assert r["revision_count"] == 1 and route_after_critic(r) == "suggest"

# the critic's answer goes back to the model as the reply to the submission
reply = r["messages"][-1]
assert reply.type == "tool" and reply.tool_call_id == "c1"
assert json.loads(reply.content)["accepted"] == ["p004"]

# exact repeat of a past gift (Dani got p001); late delivery; over budget is only a warning
r = run(dani, searched=["p001", "p005", "p004"], event_date="2026-11-30", budget=230,
        submitted=[("p001", "x"), ("p005", "x"), ("p004", "x")])
p = problems(r)
assert "exact repeat" in p["p001"]
assert "arrives in 6 days, event in 5" in p["p005"], "p004 arrives in 5 days: exactly in time"
assert r["cards"][0]["catalog_id"] == "p004" and r["cards"][0]["warnings"] == []

r = run(dani, searched=["p004"], budget=200, submitted=[("p004", "x")])
assert r["cards"][0]["warnings"] == ["over budget"], "price 220 > budget 200: soft, a warning"

# accepted cards are kept; only the missing ones are added; full -> present
kept = [{"catalog_id": "p004", "name": "", "price_ils": 0, "reason": "", "warnings": []}]
r = run(dani, searched=["p004", "p008", "p009"], cards=kept, submitted=[("p004", "x"), ("p008", "x"), ("p009", "x")])
assert [c["catalog_id"] for c in r["cards"]] == ["p004", "p008", "p009"]
assert "p004" not in problems(r), "the submission is the full set: an accepted card in it is not a problem"
assert json.loads(r["messages"][-1].content)["still_needed"] == 0
assert route_after_critic(r) == "present"

# loop limit: after MAX_REVISIONS more rounds, stop even with fewer than 3 cards
r = run(friend, searched=["p006"], submitted=[("p006", "x")], revision=MAX_REVISIONS)
assert len(r["cards"]) < CARDS and route_after_critic(r) == "present"

print("check_critic: all passed")
