"""Tiny JSON-file memory store: one conversation history per session."""
import json
import os
import time
import uuid

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
MEM_FILE = os.path.join(DATA_DIR, "memory.json")
MAX_MESSAGES = 50          # per session
MAX_SESSIONS = 100         # global cap


def _load() -> dict:
    if not os.path.exists(MEM_FILE):
        return {}
    try:
        with open(MEM_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}


def _save(db: dict) -> None:
    os.makedirs(DATA_DIR, exist_ok=True)
    # keep the newest sessions only
    while len(db) > MAX_SESSIONS:
        oldest = min(db, key=lambda k: db[k].get("created", 0))
        del db[oldest]
    with open(MEM_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2)


def new_session() -> str:
    sid = uuid.uuid4().hex[:12]
    db = _load()
    db[sid] = {"created": time.time(), "messages": []}
    _save(db)
    return sid


def add_message(sid: str, role: str, content: str) -> None:
    db = _load()
    db.setdefault(sid, {"created": time.time(), "messages": []})
    db[sid]["messages"].append({"role": role, "content": content, "ts": time.time()})
    db[sid]["messages"] = db[sid]["messages"][-MAX_MESSAGES:]
    _save(db)


def history(sid: str, limit: int = 10) -> list:
    msgs = _load().get(sid, {}).get("messages", [])
    return msgs[-limit:]
