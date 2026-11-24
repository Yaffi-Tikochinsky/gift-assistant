"""CLI runner. All printing and input happen here, never inside graph nodes.

Usage: python run.py "gift request text"
Run `python seed_demo.py` once first, to load the demo recipients.
"""

import sys
import uuid

from dotenv import load_dotenv

load_dotenv()  # LangSmith settings, if present in .env

from langgraph.types import Command  # noqa: E402

from graph import MAX_STEPS, Context, build_graph  # noqa: E402
from memory import DATA_DIR, open_sqlite  # noqa: E402

store, checkpointer = open_sqlite(DATA_DIR / "memory.sqlite")
graph = build_graph(checkpointer, store)

# thread_id identifies this conversation in the checkpointer.
# recursion_limit is only a safety net: the loops stop by their own limits within MAX_STEPS.
config = {"configurable": {"thread_id": str(uuid.uuid4())}, "recursion_limit": MAX_STEPS + 1}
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

# The conversation, compactly: searches, submissions and the critic's answers.
for message in result["messages"]:
    calls = getattr(message, "tool_calls", None)
    if calls:
        print(f"[{message.type}] tool calls: {[(c['name'], c['args']) for c in calls]}")
    elif message.type == "tool" and message.name == "SubmitSuggestions":
        print(f"[critic] {message.content}")
    elif message.type in ("human", "ai"):
        print(f"[{message.type}] {message.text}")

print(f"\n[critic rounds] {result['revision_count']}")
for i, card in enumerate(result["cards"], 1):
    warnings = f"  ⚠ {', '.join(card['warnings'])}" if card["warnings"] else ""
    print(f"{i}. {card['name']} - {card['price_ils']} ₪{warnings}\n   {card['reason']}")
if len(result["cards"]) < 3:
    # Decision 6: say what blocked the remaining suggestions.
    print(f"[blocked] {result['critic_issues']}")
