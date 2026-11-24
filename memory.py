"""Long-term memory: opening the SQLite Store/checkpointer, demo data, recipient matching.

Store layout (docs/DESIGN.md, "מודל נתונים"): namespace (user_id, "recipients"),
key = recipient_id, value = one recipient profile document.
"""

import json
import sqlite3
from datetime import date
from pathlib import Path

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.store.sqlite import SqliteStore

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


def age(profile, today):
    """Age computed in code (never stored). Returns (age, is_estimate) or (None, False)."""
    if profile.get("birth_date"):
        born = date.fromisoformat(profile["birth_date"])
        had_birthday = (today.month, today.day) >= (born.month, born.day)
        return today.year - born.year - (0 if had_birthday else 1), False
    if profile.get("birth_year"):
        return today.year - profile["birth_year"], True
    return None, False
