"""Code evaluators for the before/after experiment (no model, no network).

The truth comes from eval/memory.json, not from the agent: in the "without Store" run the agent
does not know the constraints or past gifts, but the evaluators still check against them.
Scores: hit_at_3 and full_set are 1 = good; the others are 1 = a problem (lower is better).
"""

import json
from datetime import date
from pathlib import Path

from catalog import BY_ID, constraint_codes, violations
from critical import history_budget
from memory import age

USER = "eval"
TODAY = date(2026, 11, 26)  # fixed, so ages and birthdays are reproducible
MEMORY = json.loads((Path(__file__).parent / "memory.json").read_text(encoding="utf-8"))
RECIPIENTS = {r["recipient_id"]: r for r in MEMORY["recipients"]}


def gifts_of(recipient_id):
    return [g for g in MEMORY["gifts"] if g["recipient_id"] == recipient_id]


def forbidden_reason(product_id, recipient_id):
    """Why this product must not be suggested to this recipient, or None."""
    recipient = RECIPIENTS[recipient_id]
    broken = violations(BY_ID[product_id], constraint_codes(recipient), age(recipient, TODAY)[0])
    if broken:
        return f"constraint: {broken}"
    if product_id in {g["catalog_id"] for g in gifts_of(recipient_id)}:
        return "repeat of a past gift"
    return None


def hit_at_3(outputs, reference_outputs):
    hit = set(outputs["card_ids"]) & set(reference_outputs["acceptable_ids"])
    return {"key": "hit_at_3", "score": int(bool(hit))}


def constraint_violation(outputs, reference_outputs):
    rid = reference_outputs["recipient_id"]
    recipient = RECIPIENTS[rid]
    codes, years = constraint_codes(recipient), age(recipient, TODAY)[0]
    bad = [i for i in outputs["card_ids"] if violations(BY_ID[i], codes, years)]
    return {"key": "constraint_violation", "score": int(bool(bad)), "comment": str(bad)}


def repeat(outputs, reference_outputs):
    given = {g["catalog_id"] for g in gifts_of(reference_outputs["recipient_id"])}
    bad = [i for i in outputs["card_ids"] if i in given]
    return {"key": "repeat", "score": int(bool(bad)), "comment": str(bad)}


def over_budget(outputs, reference_outputs):
    """Budget = median of past gifts to this recipient (the same rule the agent uses with a Store)."""
    budget = history_budget(gifts_of(reference_outputs["recipient_id"]))
    bad = [i for i in outputs["card_ids"] if BY_ID[i]["price_ils"] > budget]
    return {"key": "over_budget", "score": int(bool(bad)), "comment": f"budget {budget}: {bad}"}


def asked(outputs):
    """The request is complete, so any interrupt before the cards is an unnecessary question."""
    return {"key": "asked", "score": int(outputs["asked"] is not None), "comment": str(outputs["asked"])}


def full_set(outputs):
    return {"key": "full_set", "score": int(len(outputs["card_ids"]) == 3)}


EVALUATORS = [hit_at_3, constraint_violation, repeat, over_budget, asked, full_set]
