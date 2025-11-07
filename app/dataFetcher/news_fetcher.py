from typing import List, Dict
from .base_fetcher import BaseFetcher
from .config import NEWSAPI_SEARCH, NEWSAPI_KEY
from .utils import http_get, iso

class NewsFetcher(BaseFetcher):
    def fetch(self, topic: str, limit: int) -> List[Dict]:
        if not NEWSAPI_KEY:
            return []
        params = {
            "q": topic,
            "pageSize": limit,
            "language": "en",
            "apiKey": NEWSAPI_KEY
        }
        data = http_get(NEWSAPI_SEARCH, params=params).json()
        out = []
        for a in data.get("articles", []):
            out.append({
                "source": "newsapi",
                "subtype": "news",
                "topic": topic,
                "title": a.get("title"),
                "summary": a.get("description"),
                "published_at": iso(a.get("publishedAt") or ""),
                "authors": [a.get("author")] if a.get("author") else [],
                "organizations": [a.get("source", {}).get("name")] if a.get("source") else [],
                "country": None,
                "location": None,
                "url": a.get("url"),
                "external_id": a.get("url"),
                "raw": a
            })
        return out
