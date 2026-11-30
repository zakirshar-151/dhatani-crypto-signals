import json, os, sqlite3, time
from pathlib import Path
from typing import Any, Dict, List
from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter()
DB_PATH = os.getenv("DHATANI_DB_PATH", "/data/dhatani.sqlite3")

def _db():
    path = Path(DB_PATH)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
    except OSError:
        path = Path("/tmp/dhatani.sqlite3")
    conn = sqlite3.connect(str(path), timeout=20)
    conn.execute("CREATE TABLE IF NOT EXISTS signal_store (id TEXT PRIMARY KEY, payload TEXT NOT NULL, updated_at INTEGER NOT NULL)")
    return conn

class SignalImport(BaseModel):
    signals: List[Dict[str, Any]] = Field(default_factory=list)

@router.get("/api/signals")
def get_signals():
    with _db() as db:
        rows = db.execute("SELECT payload FROM signal_store ORDER BY updated_at DESC").fetchall()
    signals = []
    for (raw,) in rows:
        try: signals.append(json.loads(raw))
        except (TypeError, ValueError): pass
    return {"signals": signals, "alerts": []}

@router.post("/api/signals/import")
def import_signals(body: SignalImport):
    now = int(time.time() * 1000)
    records = []
    for item in body.signals[:10000]:
        sid = str(item.get("id") or "").strip()
        if sid:
            records.append((sid, json.dumps(item, ensure_ascii=False, separators=(",", ":")), now))
    with _db() as db:
        db.executemany(
            "INSERT INTO signal_store(id,payload,updated_at) VALUES(?,?,?) "
            "ON CONFLICT(id) DO UPDATE SET payload=excluded.payload,updated_at=excluded.updated_at",
            records,
        )
        total = db.execute("SELECT COUNT(*) FROM signal_store").fetchone()[0]
    return {"ok": True, "imported": len(records), "total": total}
