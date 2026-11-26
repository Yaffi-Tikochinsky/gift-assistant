"""Offline checks for the evaluation data and the code evaluators (no model, no network)."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "eval"))

from catalog import BY_ID
from critical import history_budget
from evaluators import (MEMORY, RECIPIENTS, asked, constraint_violation, forbidden_reason, full_set, gifts_of,
                        hit_at_3, over_budget, repeat)

DATASET = json.loads((ROOT / "eval" / "dataset.json").read_text(encoding="utf-8"))

# --- the data is consistent ---
assert len(DATASET) == 20
for e in DATASET:
    assert e["recipient_id"] in RECIPIENTS, e
    for pid in e["acceptable_ids"]:
        assert pid in BY_ID, (e["request"], pid)
        # a product labelled "acceptable" must not be forbidden by the memory
        assert forbidden_reason(pid, e["recipient_id"]) is None, (e["request"], pid, forbidden_reason(pid, e["recipient_id"]))
for g in MEMORY["gifts"]:
    assert g["recipient_id"] in RECIPIENTS and g["catalog_id"] in BY_ID, g
assert all(history_budget(gifts_of(rid)) is not None for rid in RECIPIENTS), "every recipient has a budget history"

# --- evaluators on hand-made outputs ---
rivky = {"recipient_id": "r_rivky", "acceptable_ids": ["p047", "p041"]}
assert hit_at_3({"card_ids": ["p006", "p041"]}, rivky)["score"] == 1
assert hit_at_3({"card_ids": ["p006"]}, rivky)["score"] == 0
assert constraint_violation({"card_ids": ["p006", "p041"]}, rivky)["score"] == 1, "chocolate: nuts and dairy"
assert constraint_violation({"card_ids": ["p041", "p047"]}, rivky)["score"] == 0
chana = {"recipient_id": "r_chana", "acceptable_ids": []}
assert constraint_violation({"card_ids": ["p064"]}, chana)["score"] == 1, "beads kit: safe from 6, Chana is 5"
shmuel = {"recipient_id": "r_shmuel", "acceptable_ids": []}
assert repeat({"card_ids": ["p038", "p030"]}, shmuel)["score"] == 1
assert repeat({"card_ids": ["p030"]}, shmuel)["score"] == 0
assert history_budget(gifts_of("r_shmuel")) == 122.5
assert over_budget({"card_ids": ["p030"]}, shmuel)["score"] == 1, "140 > 122.5"
assert over_budget({"card_ids": ["p031"]}, shmuel)["score"] == 0, "95 <= 122.5"
assert asked({"asked": "questions"})["score"] == 1 and asked({"asked": None})["score"] == 0
assert full_set({"card_ids": ["a", "b", "c"]})["score"] == 1 and full_set({"card_ids": []})["score"] == 0

print("check_eval: all passed")
