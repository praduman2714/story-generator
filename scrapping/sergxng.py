"""
News → Multi-source scraper (NewsAPI + SearxNG)
Full-content extraction, timeline, entities, summary
Saves JSONL, supports incremental updates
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
TRIGGER_VERBS = re.compile(
    r"\b(approve[sd]?|authorize[sd]?|launch(ed|es)?|begin(s|ning)?|start(ed|s)?|"
    r"complete(d|s)?|report(ed|s)?|publish(ed|es)?|announce(d|s)?|file(d|s)?|"
    r"acquire(d|s)?|merge(d|s)?)\b", re.I
)

# --------------------------
# Helpers
# --------------------------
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

# --------------------------
# Main Page Extraction
# --------------------------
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

# --------------------------
# Summarizer
# --------------------------
def summarize(body: str, max_sentences: int = 5) -> str:
    body = normalize_ws(body)
    if not body: 
        return ""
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

# --------------------------
# Entity Extraction
# --------------------------
def extract_entities(body: str) -> Dict[str, List[str]]:
    doc = NLP(body)
    buckets = {"ORG": set(), "PERSON": set(), "GPE": set(), "LOC": set(), "DATE": set(), "PRODUCT": set()}
    for e in doc.ents:
        if e.label_ in buckets:
            buckets[e.label_].add(e.text)
    return {k: sorted(v) for k, v in buckets.items()}

# --------------------------
# Event Extraction
# --------------------------
def extract_events(content: str, base):
    events = []
    dates = re.findall(r"\b(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\.? \d{1,2},? \d{4}|\b\d{4}\b", content)

    for d in dates:
        try:
            settings = {}
            if base is not None:
                settings["RELATIVE_BASE"] = base
            
            parsed = dateparser.parse(d, settings=settings)
            if parsed:
                events.append({"date": parsed.isoformat(), "text": d})
        except Exception as e:
            continue

    return events

# --------------------------
# NewsAPI
# --------------------------
def newsapi_iter(query: str, max_articles: int, language: str):
    api_key = os.getenv("NEWSAPI_KEY") or "cb04ea79b3264344be6e82f7ca26f4f5"
    url = "https://newsapi.org/v2/everything"
    returned, seen = 0, set()

    params = {"q": query, "sortBy": "publishedAt", "language": language, "pageSize": 100, "apiKey": api_key}
    r = requests.get(url, params=params, timeout=60)
    data = r.json()

    for a in data.get("articles", []):
        u = a.get("url")
        if not u or u in seen:
            continue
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
        if returned >= max_articles: 
            return

# --------------------------
# SearxNG (page 1 + page 2)
# --------------------------
def searxng_iter(query: str, max_articles: int, language: str):
    base_url = "https://searxng.merai.app/"
    seen = set()
    returned = 0

    for page in [1, 2, 3]:
        params = {
            "q": query,
            "categories": "news",
            "language": "en-US",
            "safesearch": 2,
            "format": "json",
            "pageno": page
        }

        try:
            r = requests.get(base_url, params=params, timeout=20, verify=False)
            data = r.json()
        except Exception as e:
            print(f"[WARN] SearxNG request failed: {e}")
            return

        for a in data.get("results", []):
            url = a.get("url")
            if not url or url in seen:
                continue
            seen.add(url)

            pub = a.get("publishedDate") or None
            if pub:
                try:
                    dt = dateparser.parse(pub)
                    if dt: pub = dt.date().isoformat()
                except:
                    pub = None

            yield {
                "search_query": query,
                "title": a.get("title"),
                "description": a.get("content"),
                "url": url,
                "source": "searxng",
                "published_at": pub,
            }

            returned += 1
            if returned >= max_articles:
                return

# --------------------------
# Enrich
# --------------------------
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

# --------------------------
# JSONL
# --------------------------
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

# --------------------------
# Main
# --------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--queries", required=True, help="Comma-separated list of queries (5 disease terms recommended)")
    ap.add_argument("--from", dest="date_from", required=False)
    ap.add_argument("--to", dest="date_to", required=False)
    ap.add_argument("--language", default="en")
    ap.add_argument("--max-articles", type=int, default=50)
    ap.add_argument("--out", default="out/news_enriched.jsonl")
    ap.add_argument("--update", action="store_true")
    ap.add_argument("--skip-existing", action="store_true")
    args = ap.parse_args()

    queries = [q.strip() for q in args.queries.split(",") if q.strip()]
    if len(queries) != 5:
        print(f"❗ You must provide exactly 5 diseases. Provided: {len(queries)}")
        sys.exit(1)

    print(f"[i] Disease Queries: {queries}")

    existing = load_existing_jsonl(args.out) if args.update else {}
    print(f"[i] Loaded existing records: {len(existing)}")

    store = dict(existing)
    processed = 0

    for q in queries:
        print(f"\n### Fetching for query: {q}")

        # ---- NewsAPI ----
        # for item in newsapi_iter(q, args.max_articles, args.language):
        #     uid = hashlib.md5(item["url"].encode()).hexdigest()
        #     if args.skip_existing and uid in store: continue
        #     rec = enrich_article(item)
        #     store[uid] = rec
        #     processed += 1

        # ---- SearxNG page 1 + 2 ----
        for item in searxng_iter(q, args.max_articles, args.language):
            uid = hashlib.md5(item["url"].encode()).hexdigest()
            if args.skip_existing and uid in store: continue
            rec = enrich_article(item)
            store[uid] = rec
            processed += 1

        print(f"Processed so far: {processed}")

    merged = sorted(store.values(), key=lambda x: x.get("published_at") or "", reverse=True)
    atomic_write_jsonl(args.out, merged)

    print(f"\n✅ Saved {len(merged)} records -> {args.out}")
    print(f"🆕 New / updated: {processed}")

if __name__ == "__main__":
    main()
