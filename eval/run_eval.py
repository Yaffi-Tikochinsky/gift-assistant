"""Before/after experiment in LangSmith: the same agent without a Store ("before") and with one ("after").

Usage:
    python eval/run_eval.py before
    python eval/run_eval.py after
Needs GOOGLE_API_KEY and LANGSMITH_API_KEY. Runs one example at a time (free-tier rate limits).
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")

from langgraph.checkpoint.memory import InMemorySaver  # noqa: E402
from langgraph.store.memory import InMemoryStore  # noqa: E402
from langsmith import Client, evaluate  # noqa: E402

from evaluators import EVALUATORS, MEMORY, TODAY, USER  # noqa: E402
from graph import MAX_STEPS, Context, build_graph, initial_state  # noqa: E402
from memory import gifts_ns, recipients_ns  # noqa: E402

DATASET = "gift-agent-eval"
SEED = 7  # catalog_seed: the same shuffle in both experiments
EXAMPLES = json.loads((Path(__file__).parent / "dataset.json").read_text(encoding="utf-8"))


def ensure_dataset(client):
    """Upload eval/dataset.json once. A dataset that no longer matches the file is an error, not a silent mix."""
    if client.has_dataset(dataset_name=DATASET):
        count = sum(1 for _ in client.list_examples(dataset_name=DATASET))
        if count != len(EXAMPLES):
            raise ValueError(f"LangSmith dataset {DATASET!r} has {count} examples, the file has {len(EXAMPLES)}")
        return
    client.create_dataset(DATASET, description="Complete gift requests (no questions needed), with acceptable products")
    client.create_examples(dataset_name=DATASET, examples=[
        {"inputs": {"request": e["request"]},
         "outputs": {"recipient_id": e["recipient_id"], "acceptable_ids": e["acceptable_ids"]}}
        for e in EXAMPLES
    ])


def make_target(with_store):
    def target(inputs):
        store = InMemoryStore()
        if with_store:
            for r in MEMORY["recipients"]:
                store.put(recipients_ns(USER), r["recipient_id"], r)
            for g in MEMORY["gifts"]:
                store.put(gifts_ns(USER), g["gift_id"], g)
        graph = build_graph(InMemorySaver(), store)
        config = {"configurable": {"thread_id": "eval", "catalog_seed": SEED}, "recursion_limit": MAX_STEPS + 1}
        result = graph.invoke(initial_state(inputs["request"]), config, context=Context(user_id=USER, today=TODAY))
        # Every run stops at an interrupt: the cards (feedback), or an earlier, unnecessary question.
        payload = result["__interrupt__"][0].value
        if payload["kind"] != "feedback":
            return {"asked": payload["kind"], "card_ids": []}
        return {"asked": None, "card_ids": [c["catalog_id"] for c in payload["cards"]]}
    return target


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("before", "after"):
        raise SystemExit("usage: python eval/run_eval.py before|after")
    with_store = sys.argv[1] == "after"
    client = Client()
    ensure_dataset(client)
    results = evaluate(
        make_target(with_store),
        data=DATASET,
        evaluators=EVALUATORS,
        experiment_prefix=f"{sys.argv[1]}-{'store' if with_store else 'no-store'}",
        metadata={"store": with_store, "catalog_seed": SEED},
        max_concurrency=0,
        client=client,
    )
    print(results)
