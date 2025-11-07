from typing import List, Dict
from .base_fetcher import BaseFetcher
from .config import IFI_SEARCH, IFI_USER, IFI_PASSWORD
from .utils import http_get, iso

class PatentFetcher(BaseFetcher):
    def fetch(self, topic: str, limit: int) -> List[Dict]:
        if not IFI_USER or not IFI_PASSWORD:
            return []
        headers = {
            "x-user": IFI_USER,
            "x-password": IFI_PASSWORD,
            "Content-Type": "application/x-www-form-urlencoded"
        }
        params = {
            "q": topic,
            "fl": "ucid,title,publicationDate,applicant,abstract",
            "rows": limit
        }
        res = http_get(IFI_SEARCH, headers=headers, params=params).json()
        docs = res.get("response", {}).get("docs", [])
        out = []
        for d in docs:
            out.append({
                "source": "ifi_patent",
                "subtype": "patent",
                "topic": topic,
                "title": d.get("title"),
                "summary": d.get("abstract"),
                "published_at": iso(d.get("publicationDate") or ""),
                "authors": [],
                "organizations": d.get("applicant", []),
                "country": None,
                "location": None,
                "url": None,
                "external_id": d.get("ucid"),
                "raw": d
            })
        return out