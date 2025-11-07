# context_builder.py — tolerate missing fields (published_at/timeline_dates/etc.)
import json

def _first_year(published_at: str, timeline_dates):
    if timeline_dates and isinstance(timeline_dates, list) and timeline_dates and isinstance(timeline_dates[0], str):
        y = timeline_dates[0][:4]
        if y.isdigit(): return y
    if isinstance(published_at, str) and len(published_at) >= 4 and published_at[:4].isdigit():
        return published_at[:4]
    return "Unknown"

def build_news_context(docs):
    # assign simple source numbers
    sources = []
    url_to_num = {}
    n = 1
    for d in docs:
        u = d.get("url", "")
        if u and u not in url_to_num:
            url_to_num[u] = n
            sources.append({"n": n, "source": d.get("source", ""), "url": u})
            n += 1

    items = []
    for d in docs:
        u = d.get("url", "")
        items.append({
            "n": url_to_num.get(u),
            "url": u,
            "source": d.get("source", ""),
            "published_at": d.get("published_at", ""),
            "timeline_dates": d.get("timeLine", []),
            "locations": d.get("locations", []),
            # "entities": d.get("entities", {}),
            # "summary": (d.get("summary") or d.get("text") or ""),
            "text": (d.get("text") or ""),
        })

    by_year = {}
    for it in items:
        y = _first_year(it.get("published_at",""), it.get("timeLine"))
        by_year.setdefault(y, []).append(it)

    ctx = {"years": by_year}
    return json.dumps(ctx, ensure_ascii=False), sources
