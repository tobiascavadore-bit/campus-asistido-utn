import json
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4


class Tickets:
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript("""
                CREATE TABLE IF NOT EXISTS tickets (
                    id TEXT PRIMARY KEY,
                    owner TEXT NOT NULL,
                    query TEXT NOT NULL,
                    revision INTEGER NOT NULL DEFAULT 1,
                    state TEXT NOT NULL DEFAULT 'new',
                    data TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS ticket_owner ON tickets (owner, created_at);
                CREATE TABLE IF NOT EXISTS quotas (
                    bucket TEXT NOT NULL,
                    window INTEGER NOT NULL,
                    count INTEGER NOT NULL,
                    PRIMARY KEY (bucket, window)
                );
            """)

    @contextmanager
    def connection(self):
        db = sqlite3.connect(self.path, timeout=3)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    @staticmethod
    def unpack(row):
        if row is None:
            return None
        result = dict(row)
        result.pop("owner")
        result["data"] = json.loads(result["data"])
        return result

    def create(self, owner: str, query: str) -> dict:
        ticket_id = uuid4().hex
        with self.connection() as db:
            return self.unpack(db.execute(
                "INSERT INTO tickets(id, owner, query) VALUES(?, ?, ?) RETURNING *",
                (ticket_id, owner, query),
            ).fetchone())

    def get(self, owner: str, ticket_id: str) -> dict | None:
        with self.connection() as db:
            return self.unpack(db.execute(
                "SELECT * FROM tickets WHERE id=? AND owner=?", (ticket_id, owner),
            ).fetchone())

    def list(self, owner: str) -> list[dict]:
        with self.connection() as db:
            rows = db.execute(
                "SELECT * FROM tickets WHERE owner=? ORDER BY created_at DESC, rowid DESC LIMIT 40",
                (owner,),
            )
            return [self.unpack(row) for row in rows]

    def update(self, owner: str, ticket: dict, state: str, data: dict) -> dict | None:
        with self.connection() as db:
            return self.unpack(db.execute("""
                UPDATE tickets SET state=?, data=?, revision=revision+1
                WHERE id=? AND owner=? AND revision=? RETURNING *
            """, (
                state, json.dumps(data, ensure_ascii=False), ticket["id"], owner, ticket["revision"],
            )).fetchone())

    def consume(self, *limits: tuple[str, int]) -> bool:
        window = int(time.time() // 60)
        with self.connection() as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("DELETE FROM quotas WHERE window < ?", (window - 1,))
            for bucket, limit in limits:
                count = db.execute(
                    "SELECT count FROM quotas WHERE bucket=? AND window=?", (bucket, window),
                ).fetchone()
                if count and count["count"] >= limit:
                    return False
            for bucket, _ in limits:
                db.execute("""
                    INSERT INTO quotas(bucket, window, count) VALUES(?, ?, 1)
                    ON CONFLICT(bucket, window) DO UPDATE SET count=count+1
                """, (bucket, window))
        return True
