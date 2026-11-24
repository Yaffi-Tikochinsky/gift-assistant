"""CLI runner. All printing and input happen here, never inside graph nodes.

Usage: python run.py "gift request text"
Run `python seed_demo.py` once first, to load the demo recipients.
"""

import sys
import uuid

from dotenv import load_dotenv

load_dotenv()  # LangSmith settings, if present in .env

from langgraph.types import Command  # noqa: E402

from graph import Context, build_graph  # noqa: E402
from memory import DATA_DIR, open_sqlite  # noqa: E402

store, checkpointer = open_sqlite(DATA_DIR / "memory.sqlite")
graph = build_graph(checkpointer, store)

# thread_id identifies this conversation in the checkpointer.
# recursion_limit is only a safety net for the suggest <-> tools loop.
config = {"configurable": {"thread_id": str(uuid.uuid4())}, "recursion_limit": 15}
context = Context(user_id="demo")

result = graph.invoke({"messages": [("user", sys.argv[1])]}, config, context=context)


def answer_clarify(payload):
    print(payload["question"])
    for i, option in enumerate(payload["options"], 1):
        print(f"  {i}. {option['label']}")
    print("  0. none of these (new person)")
    choice = int(input("> "))
    return {"recipient_id": payload["options"][choice - 1]["recipient_id"] if choice else None}


def answer_questions(payload):
    answers = {}
    for q in payload["questions"]:
        options = f" ({' / '.join(q['options'])})" if q["options"] else ""
        print(f"{q['text']}{options}")
        answers[q["field"]] = input("> ")  # empty = skip
    return {"answers": answers}


ANSWER = {"clarify": answer_clarify, "questions": answer_questions}

# Each interrupt stops the graph; we answer and resume the same thread.
while "__interrupt__" in result:
    payload = result["__interrupt__"][0].value
    if payload["kind"] not in ANSWER:
        raise ValueError(f"unknown interrupt kind: {payload['kind']}")
    result = graph.invoke(Command(resume=ANSWER[payload["kind"]](payload)), config, context=context)

print(f"[header] {result['header']}")
for name, field in result["fields"].items():
    if field["source"] != "message":
        print(f"[assumption] {name}: {field['value']} (source: {field['source']})")
for message in result["messages"]:
    calls = getattr(message, "tool_calls", None)
    if calls:
        print(f"[{message.type}] tool calls: {[(c['name'], c['args']) for c in calls]}")
    elif message.type != "tool":
        # .text joins the text blocks (Gemini returns content as a list of blocks).
        print(f"[{message.type}] {message.text}")
