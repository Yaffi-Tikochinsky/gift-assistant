"""Long-term memory: opening the SQLite Store/checkpointer, demo data, recipient matching.

Store layout (docs/DESIGN.md, "מודל נתונים"): namespace (user_id, "recipients"),
key = recipient_id, value = one recipient profile document.
"""

import json
import sqlite3
import uuid
from datetime import date
from pathlib import Path

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.store.sqlite import SqliteStore

from catalog import BY_ID, CONSTRAINT_RULES

DATA_DIR = Path(__file__).parent / "data"
DEMO_RECIPIENTS = DATA_DIR / "demo_recipients.json"
DEMO_GIFTS = DATA_DIR / "demo_gifts.json"
# Store.search returns 10 items by default; a user's full list must fit.
MAX_RECIPIENTS = 1000


def open_sqlite(path):
    """Store and checkpointer in one SQLite file, each with its own connection.

    - isolation_level=None (autocommit) for the Store: SqliteStore opens its own
      transactions, and a default connection fails with "cannot start a transaction
      within a transaction" (this is also what SqliteStore.from_conn_string does).
    - Separate connections: on a shared one, the checkpointer's commits ended the
      Store's transaction ("cannot commit - no transaction is active").
    """
    store = SqliteStore(sqlite3.connect(path, check_same_thread=False, isolation_level=None))
    store.setup()
    checkpointer = SqliteSaver(sqlite3.connect(path, check_same_thread=False))
    checkpointer.setup()
    return store, checkpointer


def recipients_ns(user_id):
    return (user_id, "recipients")


def gifts_ns(user_id):
    return (user_id, "gifts")


def seed_demo(store, user_id):
    """Write the demo recipients and gift records for user_id (overwrites items with the same ids)."""
    for profile in json.loads(DEMO_RECIPIENTS.read_text(encoding="utf-8")):
        store.put(recipients_ns(user_id), profile["recipient_id"], profile)
    for gift in json.loads(DEMO_GIFTS.read_text(encoding="utf-8")):
        store.put(gifts_ns(user_id), gift["gift_id"], gift)


def gift_history(store, user_id, **filters):
    """Gift records, filtered by exact match on fields, e.g. recipient_id=... or occasion=..."""
    return [i.value for i in store.search(gifts_ns(user_id), filter=filters, limit=MAX_RECIPIENTS)]


def current_relation(profile):
    """The most recently learned relation, or None."""
    relations = sorted(profile["relations"], key=lambda f: f["learned_at"])
    return relations[-1]["value"] if relations else None


def find_candidates(store, user_id, name=None, relation=None):
    """Recipients matching a mention. Matching is done here in code, not by the model.

    - name matches the profile name or one of its aliases (exact, after strip)
    - relation narrows the name matches, if any of them has it
    - relation alone ("for my brother") matches by relation
    """
    profiles = [i.value for i in store.search(recipients_ns(user_id), limit=MAX_RECIPIENTS)]
    if name:
        name = name.strip()
        by_name = [p for p in profiles if name == p["name"] or name in p["aliases"]]
        if relation:
            by_both = [p for p in by_name if current_relation(p) == relation]
            if by_both:
                return by_both
        return by_name
    if relation:
        return [p for p in profiles if current_relation(p) == relation]
    return []


def save_closing(store, user_id, today, state, decision):
    """Write to the Store only what the closing gate approved (decision 7). Returns what was written.

    - A new recipient that the user chose not to save: nothing is stored about them (no facts, no gift).
    - Approved facts go to the profile list of their kind; a constraint outside the vocabulary
      goes to unchecked_constraints.
    - A chosen card or "bought something else" becomes a gift record with status "planned".
    """
    written = {"recipient_id": None, "facts": [], "gift": None}
    is_new = state["recipient_is_new"]
    if is_new and not decision["save_recipient"]:
        return written

    recipient = dict(state["recipient"])
    if is_new:
        recipient["recipient_id"] = f"r_{uuid.uuid4().hex[:8]}"  # the temporary id becomes a permanent one
        if decision["label"]:
            recipient["label"] = decision["label"]
    approved = [state["learned_facts"][i] for i in decision["approved_facts"]]
    for f in approved:
        if f["kind"] == "constraint":
            key = "constraints" if f["value"] in CONSTRAINT_RULES else "unchecked_constraints"
        else:
            key = f["kind"]
        recipient[key] = recipient[key] + [{"value": f["value"], "learned_at": f["learned_at"], "source": f["source"]}]
    if is_new or approved:
        store.put(recipients_ns(user_id), recipient["recipient_id"], recipient)
        written["recipient_id"], written["facts"] = recipient["recipient_id"], approved

    if decision["choice"] in ("card", "other"):
        product = BY_ID[decision["catalog_id"]] if decision["choice"] == "card" else None
        fields = state["fields"]
        gift = {
            "gift_id": f"g_{uuid.uuid4().hex[:8]}",
            "recipient_id": recipient["recipient_id"],
            "date": fields["event_date"]["value"],
            "occasion": fields["occasion"]["value"],
            "relation_at_time": current_relation(recipient),
            "item": product["name"] if product else decision["other_item"],
            "catalog_id": product["id"] if product else None,
            "category": product["category"] if product else None,
            "amount": product["price_ils"] if product else decision["other_amount"],
            "status": "planned",
            "reaction": {"value": "unknown", "date": None},
            "source": "agent" if product else "user",
            "recorded_at": today.isoformat(),
        }
        store.put(gifts_ns(user_id), gift["gift_id"], gift)
        written["gift"] = gift
    return written


def age(profile, today):
    """Age computed in code (never stored). Returns (age, is_estimate) or (None, False)."""
    if profile.get("birth_date"):
        born = date.fromisoformat(profile["birth_date"])
        had_birthday = (today.month, today.day) >= (born.month, born.day)
        return today.year - born.year - (0 if had_birthday else 1), False
    if profile.get("birth_year"):
        return today.year - profile["birth_year"], True
    return None, False
