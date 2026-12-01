"""Where reminders are saved. Supabase (cloud Postgres) if configured, else a local SQLite file.
Both expose the same methods so the rest of the code does not care."""
import json
import logging
import sqlite3
import threading
import uuid
from datetime import datetime, timezone
from functools import lru_cache

from app.config import get_settings

log = logging.getLogger(__name__)


def _row(d: dict) -> dict:
    d = dict(d)
    d["active"] = bool(d.get("active", True))
    so = d.get("sent_offsets") or []
    d["sent_offsets"] = json.loads(so) if isinstance(so, str) else list(so)
    return d


class SQLiteStore:
    name = "sqlite"

    def __init__(self, path: str):
        self.path, self._lock = path, threading.Lock()
        with self._conn() as c:
            c.execute("""CREATE TABLE IF NOT EXISTS reminders(id TEXT PRIMARY KEY, cnr TEXT, name TEXT, phone TEXT,
                language TEXT, case_title TEXT, court TEXT, next_hearing TEXT, sent_offsets TEXT DEFAULT '[]',
                active INTEGER DEFAULT 1, created_at TEXT)""")

    def _conn(self):
        c = sqlite3.connect(self.path)
        c.row_factory = sqlite3.Row
        return c

    def add(self, rec: dict) -> dict:
        rec = {**rec, "id": uuid.uuid4().hex, "active": 1, "sent_offsets": "[]",
               "created_at": datetime.now(timezone.utc).isoformat()}
        with self._lock, self._conn() as c:
            c.execute("INSERT INTO reminders VALUES(:id,:cnr,:name,:phone,:language,:case_title,:court,:next_hearing,"
                      ":sent_offsets,:active,:created_at)", rec)
        return _row(rec)

    def list_active(self) -> list[dict]:
        with self._conn() as c:
            return [_row(r) for r in c.execute("SELECT * FROM reminders WHERE active=1")]

    def get(self, rid: str) -> dict | None:
        with self._conn() as c:
            r = c.execute("SELECT * FROM reminders WHERE id=?", (rid,)).fetchone()
            return _row(r) if r else None

    def mark_sent(self, rid: str, offset: int):
        r = self.get(rid)
        if r:
            offs = sorted(set(r["sent_offsets"] + [offset]))
            with self._lock, self._conn() as c:
                c.execute("UPDATE reminders SET sent_offsets=? WHERE id=?", (json.dumps(offs), rid))

    def deactivate(self, rid: str):
        with self._lock, self._conn() as c:
            c.execute("UPDATE reminders SET active=0 WHERE id=?", (rid,))


class SupabaseStore:
    name = "supabase"

    def __init__(self, url: str, key: str):
        from supabase import create_client

        self.t = create_client(url, key).table("reminders")

    def add(self, rec: dict) -> dict:
        rec = {**rec, "active": True, "sent_offsets": []}
        return _row(self.t.insert(rec).execute().data[0])

    def list_active(self) -> list[dict]:
        return [_row(r) for r in self.t.select("*").eq("active", True).execute().data]

    def get(self, rid: str) -> dict | None:
        d = self.t.select("*").eq("id", rid).limit(1).execute().data
        return _row(d[0]) if d else None

    def mark_sent(self, rid: str, offset: int):
        r = self.get(rid)
        if r:
            self.t.update({"sent_offsets": sorted(set(r["sent_offsets"] + [offset]))}).eq("id", rid).execute()

    def deactivate(self, rid: str):
        self.t.update({"active": False}).eq("id", rid).execute()


@lru_cache
def get_store():
    s = get_settings()
    if s.supabase_url and s.supabase_key:
        try:
            return SupabaseStore(s.supabase_url, s.supabase_key)
        except Exception as e:
            log.error("Supabase configured but unavailable (%s). Using SQLite instead.", e)
    return SQLiteStore(s.sqlite_path)
