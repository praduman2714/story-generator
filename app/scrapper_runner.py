# app/scraper_runner.py
import os
import sys
from typing import List, Dict
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


# import the helpers from your scraper file
# (this assumes your file is named "news_api_scrape_to_json.py" and is importable)
from  scrapping.news_scrapping import (
    newsapi_iter,
    enrich_article,
    load_existing_jsonl,
    atomic_write_jsonl,
)

def scrape_to_jsonl(
    query: str,
    date_from: str,
    date_to: str,
    out_path: str,
    language: str = "en",
    max_articles: int = 200,
    update: bool = True,
    skip_existing: bool = True,
) -> str:
    """
    Runs the scraper and writes/updates the JSONL at out_path.
    Returns the out_path.
    """
    # prepare existing index (for fast incremental runs)
    existing = load_existing_jsonl(out_path) if (update and os.path.exists(out_path)) else {}
    new_index = dict(existing)

    processed = 0
    for item in newsapi_iter(query, date_from, date_to, language, max_articles, sleep_sec=0.5):
        uid = __import__("hashlib").md5((item.get("url") or "").encode()).hexdigest()
        if skip_existing and uid in new_index:
            continue
        rec = enrich_article(item)
        new_index[uid] = rec
        processed += 1

    # sort by published_at desc
    def sort_key(x: Dict):
        ts = x.get("published_at") or ""
        return (ts, x.get("fetched_title") or x.get("title") or "")

    merged_records = sorted(new_index.values(), key=sort_key, reverse=True)
    atomic_write_jsonl(out_path, merged_records)
    return out_path


def read_jsonl(out_path: str) -> List[Dict]:
    """Load all records from the JSONL file into a list."""
    rows: List[Dict] = []
    if not os.path.exists(out_path):
        return rows
    with open(out_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(__import__("json").loads(line))
            except Exception:
                continue
    return rows
