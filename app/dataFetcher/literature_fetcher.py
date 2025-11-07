from typing import List, Dict
from .base_fetcher import BaseFetcher
from .config import PUBMED_ESEARCH, PUBMED_ESUMMARY, CT_V2_STUDIES, NCBI_API_KEY
from .utils import http_get, iso

class LiteratureFetcher(BaseFetcher):
    def fetch_pubmed(self, topic: str, limit: int) -> List[Dict]:
        params = {"db": "pubmed", "term": topic, "retmax": limit, "retmode": "json"}
        if NCBI_API_KEY:
            params["api_key"] = NCBI_API_KEY
        ids = http_get(PUBMED_ESEARCH, params=params).json().get("esearchresult", {}).get("idlist", [])
        if not ids:
            return []
        summary = http_get(PUBMED_ESUMMARY, params={"db": "pubmed", "id": ",".join(ids), "retmode": "json"}).json()
        out = []
        for pid in ids:
            it = summary.get("result", {}).get(pid, {})
            if not it:
                continue
            out.append({
                "source": "pubmed",
                "subtype": "publication",
                "topic": topic,
                "title": it.get("title"),
                "summary": it.get("sortfirstauthor") or "",
                "published_at": iso(it.get("pubdate") or ""),
                "authors": [],
                "organizations": [],
                "country": None,
                "location": None,
                "url": f"https://pubmed.ncbi.nlm.nih.gov/{pid}/",
                "external_id": pid,
                "raw": it
            })
        return out

    def fetch_clinicaltrials(self, topic: str, limit: int) -> List[Dict]:
        # v2 API supports pageSize param
        data = http_get(
            CT_V2_STUDIES, 
            params={
                "query.cond": topic,   # ✅ fixed key
                "format": "json", 
                # "pageSize": limit
                }
            ).json()
        out = []
        for s in data.get("studies", []):
            p = s.get("protocolSection", {})
            ident = p.get("identificationModule", {})
            status = p.get("statusModule", {})
            sponsor = p.get("sponsorCollaboratorsModule", {})
            out.append({
                "source": "clinicaltrials",
                "subtype": "trial",
                "topic": topic,
                "title": ident.get("briefTitle"),
                "summary": "",
                "published_at": iso(status.get("startDateStruct", {}).get("date") or ""),
                "authors": [],
                "organizations": [sponsor.get("leadSponsor", {}).get("name")] if sponsor.get("leadSponsor") else [],
                "country": None,
                "location": None,
                "url": f"https://clinicaltrials.gov/search?cond={topic}",
                "external_id": ident.get("nctId"),
                "raw": s
            })
        return out

    def fetch(self, topic: str, limit: int) -> List[Dict]:
        pubmed = self.fetch_pubmed(topic, limit)
        trials = self.fetch_clinicaltrials(topic, limit)
        return pubmed + trials
