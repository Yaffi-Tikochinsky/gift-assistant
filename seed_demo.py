"""Write the demo recipients into the local SQLite memory, for user "demo".

Usage: python seed_demo.py
"""

from memory import DATA_DIR, open_sqlite, seed_demo

DB_PATH = DATA_DIR / "memory.sqlite"

store, _ = open_sqlite(DB_PATH)
seed_demo(store, "demo")
print(f"demo recipients written to {DB_PATH}")
