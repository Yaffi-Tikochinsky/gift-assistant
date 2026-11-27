"""Offline check of the web server endpoints, with a stub graph instead of the agent (no model, no network)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi.testclient import TestClient
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt
from typing_extensions import TypedDict

from graph import Context
from server import create_app


class StubState(TypedDict, total=False):
    messages: list
    shown_ids: list
    feedback: list
    round_start: int
    saved: dict


def stub_node(state: StubState):
    # Same contract as the agent: an interrupt with a "kind", then a structured resume value.
    answer = interrupt({"kind": "clarify", "question": "Which recipient?", "options": [{"recipient_id": "r1", "label": "A"}]})
    return {"saved": {"chosen": answer["recipient_id"]}}


builder = StateGraph(StubState)
builder.add_node("stub", stub_node)
builder.add_edge(START, "stub")
builder.add_edge("stub", END)
client = TestClient(create_app(builder.compile(checkpointer=InMemorySaver()), Context(user_id="test")))

r = client.post("/api/start", json={"text": "gift for A"})
assert r.status_code == 200, r.text
data = r.json()
assert data["interrupt"]["kind"] == "clarify" and data["saved"] is None
thread_id = data["thread_id"]

r = client.post("/api/resume", json={"thread_id": thread_id, "resume": {"recipient_id": "r1"}})
assert r.status_code == 200, r.text
assert r.json() == {"thread_id": thread_id, "interrupt": None, "saved": {"chosen": "r1"}}

assert client.post("/api/start", json={}).status_code == 422, "missing text is rejected by the request model"
assert "סוכן מתנות" in client.get("/").text
assert "renderClosing" in client.get("/static/app.js").text

print("check_server: all passed")
