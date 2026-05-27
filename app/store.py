import sqlite3
from pathlib import Path
from typing import Iterable

from app.models import Item


class Store:
    def __init__(self, db_path: str):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self._init_db()

    def _init_db(self):
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sent_items (
                dedupe_key TEXT PRIMARY KEY,
                title TEXT,
                sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        self.conn.commit()

    def already_sent(self, item: Item) -> bool:
        cur = self.conn.execute(
            "SELECT 1 FROM sent_items WHERE dedupe_key = ? LIMIT 1",
            (item.dedupe_key,),
        )
        return cur.fetchone() is not None

    def mark_sent_many(self, items: Iterable[Item]):
        self.conn.executemany(
            "INSERT OR IGNORE INTO sent_items (dedupe_key, title) VALUES (?, ?)",
            [(i.dedupe_key, i.title) for i in items],
        )
        self.conn.commit()
