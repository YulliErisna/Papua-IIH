"""
backend/core/store.py

Lightweight in-memory + JSON file data store.
Digunakan untuk Papua-IIH v4 tanpa database eksternal.

Fitur:
- In-memory cache
- Persist ke JSON
- Thread-safe sederhana
- Atomic file write (anti corrupt)
"""

from __future__ import annotations
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from threading import Lock

# =========================
# CONFIG
# =========================
DATA_DIR = Path(os.environ.get("DATA_DIR", "/tmp/papua_iih_data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)

# cache & lock
_stores: dict[str, dict] = {}
_locks: dict[str, Lock] = {}


# =========================
# INTERNAL UTIL
# =========================
def _get_lock(collection: str) -> Lock:
    if collection not in _locks:
        _locks[collection] = Lock()
    return _locks[collection]


def _path(collection: str) -> Path:
    return DATA_DIR / f"{collection}.json"


def _load(collection: str) -> dict:
    if collection in _stores:
        return _stores[collection]

    p = _path(collection)
    if p.exists():
        try:
            data = json.loads(p.read_text())
            if not isinstance(data, dict):
                data = {}
        except Exception:
            data = {}
    else:
        data = {}

    _stores[collection] = data
    return data


def _atomic_write(path: Path, data: dict) -> None:
    temp_path = path.with_suffix(".tmp")
    temp_path.write_text(json.dumps(data, ensure_ascii=False, indent=2))
    temp_path.replace(path)


def _save(collection: str) -> None:
    p = _path(collection)
    _atomic_write(p, _stores.get(collection, {}))


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


# =========================
# CRUD OPERATIONS
# =========================
def create(collection: str, data: dict) -> dict:
    if not isinstance(data, dict):
        raise ValueError("Data harus berupa dictionary")

    with _get_lock(collection):
        store = _load(collection)

        id_ = str(uuid4())
        now = _now()

        new_data = {
            **data,
            "id": id_,
            "created_at": now,
            "updated_at": now,
        }

        store[id_] = new_data
        _save(collection)

        return new_data


def get_all(collection: str) -> list[dict]:
    with _get_lock(collection):
        return list(_load(collection).values())


def get_one(collection: str, id_: str) -> dict | None:
    with _get_lock(collection):
        return _load(collection).get(id_)


def update(collection: str, id_: str, data: dict) -> dict | None:
    if not isinstance(data, dict):
        raise ValueError("Data harus berupa dictionary")

    with _get_lock(collection):
        store = _load(collection)

        if id_ not in store:
            return None

        # jangan overwrite field penting
        data.pop("id", None)
        data.pop("created_at", None)

        store[id_].update(data)
        store[id_]["updated_at"] = _now()

        _save(collection)
        return store[id_]


def delete(collection: str, id_: str) -> bool:
    with _get_lock(collection):
        store = _load(collection)

        if id_ not in store:
            return False

        del store[id_]
        _save(collection)
        return True