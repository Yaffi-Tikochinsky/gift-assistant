"""CLI runner. All printing and input happen here, never inside graph nodes.

Usage: python run.py "gift request text"
Run `python seed_demo.py` once first, to load the demo recipients and gifts.
"""

import sys
import uuid

from dotenv import load_dotenv

load_dotenv()  # LangSmith settings, if present in .env

from langgraph.types import Command  # noqa: E402

from graph import MAX_STEPS, Context, build_graph, initial_state  # noqa: E402
from memory import DATA_DIR, open_sqlite  # noqa: E402

store, checkpointer = open_sqlite(DATA_DIR / "memory.sqlite")
graph = build_graph(checkpointer, store)

# thread_id identifies this conversation in the checkpointer.
# recursion_limit is only a safety net: the loops stop by their own limits within MAX_STEPS.
config = {"configurable": {"thread_id": str(uuid.uuid4())}, "recursion_limit": MAX_STEPS + 1}
context = Context(user_id="demo")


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


def answer_feedback(payload):
    print(f"\n[header] {payload['header']}")
    for a in payload["assumptions"]:
        print(f"[assumption] {a['field']}: {a['value']} (source: {a['source']})")
    for i, card in enumerate(payload["cards"], 1):
        warnings = f"  ⚠ {', '.join(card['warnings'])}" if card["warnings"] else ""
        print(f"{i}. {card['name']} - {card['price_ils']} ₪{warnings}\n   {card['reason']}")
    if payload["blocked"]:
        print(f"[blocked] {payload['blocked']}")  # decision 6: what blocked the missing suggestions
    print("Feedback, or the word CLOSE for the close button:")
    text = input("> ")
    return {"close": True, "text": ""} if text.strip() == "CLOSE" else {"close": False, "text": text}


def answer_closing(payload):
    if payload["confirm"]:
        print(payload["confirm"])
    print("card N / other <item>;<amount> / none / continue")
    choice = input("> ").strip()
    answer = {"choice": choice.split()[0]}
    if answer["choice"] == "card":
        answer["catalog_id"] = payload["cards"][int(choice.split()[1]) - 1]["catalog_id"]
    elif answer["choice"] == "other":
        item, amount = choice[len("other "):].split(";")
        answer.update(other_item=item.strip(), other_amount=float(amount))
    if answer["choice"] == "continue":
        return answer
    for f in payload["facts"]:
        print(f"  {f['index']}. {f['kind']}: {f['value']}")
    approved = input("Facts to save (indexes separated by commas, empty = none) > ")
    answer["approved_facts"] = [int(i) for i in approved.split(",") if i.strip()]
    if payload["new_recipient"]:
        keep = input(f"Save the new recipient as '{payload['suggested_label']}'? (y / n / other label) > ").strip()
        answer["save_recipient"] = keep != "n"
        answer["label"] = None if keep in ("y", "n") else keep
    return answer


ANSWER = {"clarify": answer_clarify, "questions": answer_questions,
          "feedback": answer_feedback, "closing": answer_closing}

result = graph.invoke(initial_state(sys.argv[1]), config, context=context)

# Each interrupt stops the graph; we answer and resume the same thread.
while "__interrupt__" in result:
    payload = result["__interrupt__"][0].value
    if payload["kind"] not in ANSWER:
        raise ValueError(f"unknown interrupt kind: {payload['kind']}")
    result = graph.invoke(Command(resume=ANSWER[payload["kind"]](payload)), config, context=context)

print(f"\n[saved] {result['saved']}")
