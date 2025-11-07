"""
News → Multi-query full-content scraper + timeline/location/summary extractor (JSONL output)
Supports incremental updates and merging by article URL.
"""

from __future__ import annotations
import os, sys, json, time, argparse, re, hashlib, tempfile, shutil
from typing import Dict, List, Optional, Tuple
from datetime import datetime

import requests
import dateparser
from bs4 import BeautifulSoup

# ---- Content extraction libs ----
try:
    import trafilatura
except Exception:
    trafilatura = None

try:
    from readability import Document as ReadabilityDoc
except Exception:
    ReadabilityDoc = None

# ---- NLP ----
import spacy
try:
    NLP = spacy.load("en_core_web_sm")
except Exception:
    raise SystemExit("spaCy model not found. Run: python -m spacy download en_core_web_sm")

# ---- Summarization ----
try:
    from sumy.parsers.plaintext import PlaintextParser
    from sumy.nlp.tokenizers import Tokenizer
    from sumy.summarizers.text_rank import TextRankSummarizer
    HAS_TEXTRANK = True
except Exception:
    HAS_TEXTRANK = False


USER_AGENT = "Mozilla/5.0"
MAX_FETCH_BYTES = 1_500_000
TIMEOUT = 20
TRIGGER_VERBS = re.compile(r"\b(approve[sd]?|authorize[sd]?|launch(ed|es)?|begin(s|ning)?|start(ed|s)?|complete(d|s)?|report(ed|s)?|publish(ed|es)?|announce(d|s)?|file(d|s)?|acquire(d|s)?|merge(d|s)?)\b", re.I)


def normalize_ws(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").strip())


def http_get(url: str) -> Optional[str]:
    try:
        r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT)
        if r.status_code != 200:
            return None
        return r.content[:MAX_FETCH_BYTES].decode(r.encoding or "utf-8", errors="ignore")
    except Exception:
        return None


def extract_main_text(html: str) -> Tuple[str, str]:
    title = ""; text = ""

    if trafilatura is not None:
        try:
            text = (trafilatura.extract(html, include_comments=False, favor_recall=True, output="txt") or "").strip()
        except Exception:
            pass

    if not text and ReadabilityDoc is not None:
        try:
            doc = ReadabilityDoc(html)
            title = (doc.short_title() or "").strip()
            content_html = doc.summary(html_partial=True)
            soup = BeautifulSoup(content_html, "lxml")
            for tag in soup(["script","style","noscript"]):
                tag.decompose()
            text = soup.get_text(" ", strip=True)
        except Exception:
            pass

    if not text:
        soup = BeautifulSoup(html, "lxml")
        if soup.title and soup.title.string:
            title = soup.title.string.strip()
        for tag in soup(["script","style","noscript","header","footer","nav","form"]):
            tag.decompose()
        text = soup.get_text(" ", strip=True)

    return title, normalize_ws(text)


def summarize(body: str, max_sentences: int = 5) -> str:
    body = normalize_ws(body)
    if not body: return ""
    if HAS_TEXTRANK:
        try:
            parser = PlaintextParser.from_string(body, Tokenizer("english"))
            summarizer = TextRankSummarizer()
            sents = summarizer(parser.document, max_sentences)
            return normalize_ws(" ".join(str(s) for s in sents))
        except Exception:
            pass
    paras = [p.strip() for p in body.split("\n") if p.strip()]
    return " ".join(paras[:2])[:1500]


def extract_entities(body: str) -> Dict[str, List[str]]:
    doc = NLP(body)
    buckets = {"ORG": set(), "PERSON": set(), "GPE": set(), "LOC": set(), "DATE": set(), "PRODUCT": set()}
    for e in doc.ents:
        if e.label_ in buckets:
            buckets[e.label_].add(e.text)
    return {k: sorted(v) for k, v in buckets.items()}


def extract_events(body: str, published_at: Optional[str]) -> List[Dict]:
    events: List[Dict] = []
    doc = NLP(body)
    base = dateparser.parse(published_at) if published_at else None
    for sent in doc.sents:
        s = sent.text.strip()
        if not TRIGGER_VERBS.search(s):
            continue
        ents = NLP(s).ents
        raw_dates = [e.text for e in ents if e.label_ == "DATE"]
        places = [e.text for e in ents if e.label_ in ("GPE","LOC")]
        norm_dates = []
        for d in raw_dates:
            parsed = dateparser.parse(d, settings={"RELATIVE_BASE": base})
            if parsed:
                norm_dates.append(parsed.date().isoformat())
        events.append({"sentence": s, "dates": norm_dates or raw_dates, "places": places})
        if len(events) >= 10:
            break
    return events


# -------------------------------
# NewsAPI Iterator (paginated)
# -------------------------------
def newsapi_iter(query: str, max_articles: int, language: str):
    api_key = os.getenv("NEWSAPI_KEY") or "cb04ea79b3264344be6e82f7ca26f4f5"
    url = "https://newsapi.org/v2/everything"
    returned = 0
    seen = set()

    params = {"q": query, "sortBy": "publishedAt", "language": language, "pageSize": 100, "apiKey": api_key}
    r = requests.get(url, params=params, timeout=60)
    data = r.json()

    for a in data.get("articles", []):
        u = a.get("url")
        if not u or u in seen: continue
        seen.add(u)
        yield {
            "search_query": query,
            "title": a.get("title"),
            "description": a.get("description"),
            "url": u,
            "source": (a.get("source") or {}).get("name"),
            "published_at": a.get("publishedAt"),
        }
        returned += 1
        if returned >= max_articles: return


# -------------------------------
# Enrichment
# -------------------------------
def enrich_article(item: Dict) -> Dict:
    url = item.get("url"); published_at = item.get("published_at")
    uid = hashlib.md5((url or "").encode()).hexdigest()

    html = http_get(url)
    if not html:
        return {**item, "id": uid, "fetch_ok": False, "is_paywalled": True}

    ft_title, content = extract_main_text(html)
    return {
        **item,
        "id": uid,
        "fetch_ok": True,
        "is_paywalled": False,
        "fetched_title": ft_title or item.get("title"),
        "content": content,
        "summary": summarize(content),
        "entities": extract_entities(content),
        "events": extract_events(content, published_at),
    }


# -------------------------------
# JSONL Helpers
# -------------------------------
def load_existing_jsonl(path: str) -> Dict[str, Dict]:
    index = {}
    if not os.path.exists(path): return index
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip(): continue
            obj = json.loads(line)
            uid = obj.get("id") or hashlib.md5((obj.get("url") or "").encode()).hexdigest()
            index[uid] = obj
    return index


def atomic_write_jsonl(path: str, records: List[Dict]):
    d = os.path.dirname(path) or "."
    os.makedirs(d, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", delete=False, dir=d, encoding="utf-8") as tmp:
        for rec in records:
            tmp.write(json.dumps(rec, ensure_ascii=False) + "\n")
        tmp_path = tmp.name
    shutil.move(tmp_path, path)


# -------------------------------
# Main
# -------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--queries", required=True, help="Comma-separated list of queries")
    ap.add_argument("--from", dest="date_from", required=True)
    ap.add_argument("--to", dest="date_to", required=True)
    ap.add_argument("--language", default="en")
    ap.add_argument("--max-articles", type=int, default=200)
    ap.add_argument("--out", default="out/news_enriched.jsonl")
    ap.add_argument("--update", action="store_true")
    ap.add_argument("--skip-existing", action="store_true")
    args = ap.parse_args()

    queries = [q.strip() for q in args.queries.split(",") if q.strip()]
    print(f"[i] Queries: {queries}")

    # Load existing file
    existing = load_existing_jsonl(args.out) if args.update else {}
    print(f"[i] Loaded existing records: {len(existing)}")

    store = dict(existing)
    processed = 0

    for q in queries:
        print(f"\n### Fetching for query: {q}")
        for item in newsapi_iter(q, args.max_articles, args.language):
            uid = hashlib.md5(item["url"].encode()).hexdigest()
            if args.skip_existing and uid in store:
                continue
            rec = enrich_article(item)
            store[uid] = rec
            processed += 1
            if processed % 20 == 0:
                print(f"Processed {processed} articles so far…")

    merged = sorted(store.values(), key=lambda x: x.get("published_at") or "", reverse=True)
    atomic_write_jsonl(args.out, merged)

    print(f"\n✅ Saved {len(merged)} records -> {args.out}")
    print(f"🆕 New / updated: {processed}")


if __name__ == "__main__":
    main()
