# app/jsonl_reader.py
from typing import Iterable, Dict, List, Optional
import json, os

def stream_jsonl(path: str) -> Iterable[Dict]:
    """Yield one JSON object per line from a .jsonl file."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                # Skip malformed lines instead of failing the whole request
                continue

def read_jsonl(
    path: str,
    contains: Optional[str] = None,   # full-text filter across title/summary/content
    limit: int = 100,
    offset: int = 0,
) -> List[Dict]:
    contains_lc = (contains or "").lower().strip()
    rows: List[Dict] = []
    skipped = 0
    for obj in stream_jsonl(path):
        if contains_lc:
            hay = " ".join([
                str(obj.get("title") or ""),
                str(obj.get("summary") or ""),
                str(obj.get("content") or ""),
            ]).lower()
            if contains_lc not in hay:
                continue
        if skipped < offset:
            skipped += 1
            continue
        rows.append(obj)
        if len(rows) >= limit:
            break
    return rows

def jsonl_count(path: str) -> int:
    """Fast-ish count of lines/records (skips empty lines)."""
    if not os.path.exists(path):
        return 0
    c = 0
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                c += 1
    return c
