"""Small JSON-backed conversation store with atomic, thread-safe updates.

This store is intended for a single-process local deployment. For multiple workers
or multiple machines, replace it with a transactional database.
"""
import json
import os
import tempfile
import threading
import time
import uuid
from typing import Any

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
MEM_FILE = os.path.join(DATA_DIR, "memory.json")
MAX_MESSAGES = 50
MAX_SESSIONS = 100
_LOCK = threading.RLock()
_ALLOWED_ROLES = {"user", "assistant"}


def _load() -> dict[str, dict[str, Any]]:
    if not os.path.exists(MEM_FILE):
        return {}
    try:
        with open(MEM_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, OSError):
        return {}
    if not isinstance(data, dict):
        return {}
    valid = {}
    for session_id, session in data.items():
        if not isinstance(session_id, str) or not isinstance(session, dict):
            continue
        messages = session.get("messages")
        if not isinstance(messages, list):
            continue
        valid_messages = [
            item for item in messages
            if isinstance(item, dict)
            and item.get("role") in _ALLOWED_ROLES
            and isinstance(item.get("content"), str)
        ]
        created = session.get("created", 0)
        if not isinstance(created, (int, float)) or isinstance(created, bool):
            created = 0
        valid[session_id] = {
            "created": created,
            "messages": valid_messages[-MAX_MESSAGES:],
        }
    return valid


def _save(db: dict[str, dict[str, Any]]) -> None:
    os.makedirs(DATA_DIR, exist_ok=True)
    while len(db) > MAX_SESSIONS:
        oldest = min(db, key=lambda key: db[key].get("created", 0))
        del db[oldest]

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", dir=DATA_DIR, prefix=".memory-", suffix=".tmp",
            delete=False,
        ) as file:
            temp_path = file.name
            json.dump(db, file, ensure_ascii=False, indent=2)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temp_path, MEM_FILE)
    finally:
        if temp_path and os.path.exists(temp_path):
            os.unlink(temp_path)


def new_session() -> str:
    session_id = uuid.uuid4().hex
    with _LOCK:
        db = _load()
        db[session_id] = {"created": time.time(), "messages": []}
        _save(db)
    return session_id


def add_message(session_id: str, role: str, content: str) -> None:
    if role not in _ALLOWED_ROLES:
        raise ValueError("Unsupported message role")
    if not isinstance(content, str):
        raise TypeError("Message content must be text")
    with _LOCK:
        db = _load()
        db.setdefault(session_id, {"created": time.time(), "messages": []})
        db[session_id]["messages"].append(
            {"role": role, "content": content, "ts": time.time()}
        )
        db[session_id]["messages"] = db[session_id]["messages"][-MAX_MESSAGES:]
        _save(db)


def history(session_id: str, limit: int = 10) -> list[dict[str, Any]]:
    if not isinstance(limit, int) or limit < 0:
        raise ValueError("History limit must be a non-negative integer")
    with _LOCK:
        messages = _load().get(session_id, {}).get("messages", [])
        return messages[-limit:] if limit else []
