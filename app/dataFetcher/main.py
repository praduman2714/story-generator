from datetime import datetime
import json
import time
from fastapi import FastAPI, HTTPException
import requests
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from typing import List, Dict, Literal, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import os
import sys
from newsapi import NewsApiClient

from app.rag_service.news_story_engine.main import run_news_story_pipeline
from app.schemas.news_request import NewsRequest
from app.scrapper_runner import read_jsonl, scrape_to_jsonl
from app.vector_store_service.vector_db.news_embedding_pipeline import store_news_in_milvus
# Add absolute path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from .config import DEFAULT_LIMIT, OUTPUT_DIR, NEWSAPI_KEY, OUTPUT_DIR_NEWS, OUTPUT_DIR_NEWS_1
from .literature_fetcher import LiteratureFetcher
from .patent_fetcher import PatentFetcher
from .news_fetcher import NewsFetcher
from .utils import write_ndjson

# ✅ NEW IMPORT: for storing fetched data in Cassandra
# from dataProcessing.main import process_and_store
# from dataProcessing.main import process_and_store

from dataProcessing.main import process_and_store
from vector_store_service.main import store_in_melvis
from rag_service.main import run_biomedical_story_pipeline
from fastapi import FastAPI

app = FastAPI(
    title="Biomedical Data Ingestion Service",
    description=(
        "Collects biomedical data from multiple sources (PubMed, IFI, WHO, NewsAPI) "
        "and ingests it into Cassandra and Melvis for storage, indexing, and search."
    ),
    version="1.1.0"
)


# -------------------------------
# Root Route
# -------------------------------
@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse(url="/docs")

newsapi = NewsApiClient(NEWSAPI_KEY)

# -------------------------------
# Models
# -------------------------------
class FetchRequest(BaseModel):
    topic: str
    limit: int = DEFAULT_LIMIT
    persist: bool = True   # default True to save and store
    store_in_db: bool = True  # NEW: if True, automatically store in Cassandra

class FetchNewsRequest(BaseModel):
    query: str = "malaria"
    categories: str = "news"
    language: str = 'en'
    time_range: str | None = None

class FetchNewsFromNewsOrgRequest(BaseModel):
    query: str
    date_from: str  # "YYYY-MM-DD"
    date_to: str    # "YYYY-MM-DD"
    language: Optional[str] = "en"
    max_articles: Optional[int] = 200
    out_path: Optional[str] = "out/news_enriched.jsonl"
    update: Optional[bool] = True
    skip_existing: Optional[bool] = True

    
class FetchResponse(BaseModel):
    topic: str
    count: int
    stored: bool = False
    message: str
    records: List[Dict] = []
    story: str | None = None


def read_jsonl(path: str):
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)


# -------------------------------
# Orchestrator
# -------------------------------
def run_fetchers(topic: str, limit: int) -> List[Dict]:
    fetchers = [
        LiteratureFetcher(),
        PatentFetcher(),
        NewsFetcher(),
    ]
    out: List[Dict] = []
    with ThreadPoolExecutor(max_workers=min(8, len(fetchers))) as ex:
        futures = [ex.submit(f.fetch, topic, limit) for f in fetchers]
        for fut in as_completed(futures):
            try:
                out.extend(fut.result() or [])
            except Exception as e:
                print("fetcher error:", str(e))
    return out

# -------------------------------
# Main Endpoint
# -------------------------------
@app.post("/fetch", response_model=FetchResponse)
def fetch(req: FetchRequest):
    print(f"🔍 Fetching data for topic '{req.topic}' ...")
    records = run_fetchers(req.topic, req.limit)

    if not records:
        return FetchResponse(
            topic=req.topic,
            count=0,
            stored=False,
            message="No records found for this topic.",
            records=[]
        )

    # Save to NDJSON file if persist=True
    if req.persist:
        out_path = os.path.join(OUTPUT_DIR, f"{req.topic}.ndjson")
        write_ndjson(records, out_path)
        print(f"📝 Saved fetched data to {out_path}")

    # ✅ NEW: Store in Cassandra and Milvus
    stored = False
    story_output = None
    if req.store_in_db:
        try:
            # 1️⃣ Store in Cassandra
            process_and_store(req.topic)

            # 2️⃣ Store in Milvus (embeddings)
            store_in_melvis(req.topic)

            stored = True
            msg = f"✅ Successfully stored {len(records)} records in Cassandra and Milvus."

            # 3️⃣ Generate story via RAG service
            print(f"🧠 Generating story for topic '{req.topic}' ...")
            story_output = run_biomedical_story_pipeline(req.topic)
            print("✅ Story generated successfully.")

        except Exception as e:
            msg = f"⚠️ Data fetched but failed in processing: {e}"
            print(msg)
    else:
        msg = "Fetched data only; not stored in database."

    response = FetchResponse(
        topic=req.topic,
        count=len(records),
        stored=stored,
        message=msg,
        records=records[:5]  # just preview few
    )

    # ✅ Attach the story if generated
    if story_output:
        response.story = story_output

    return response


@app.post("/fetch/news")
def fetchNews(req: FetchNewsRequest):
    print(f"🔍Fetching news of the topic {req.query}")
    url = "http://searxng.merai.app/"
    params = {
        "q": req.query,
        "language": "en",
        "format": "json",
        "categories": req.categories,
    }
    if req.time_range : 
        params["time_range"] = req.time_range

    print(params)
    try:
        response = requests.get(
            url, 
            params,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            verify=False
        )
        response.raise_for_status()
        data = response.json()
        # store in milvus
        store_news_in_milvus(data)
        # generate the stroy
        print(f"🧠 Generating story for topic '{req.query}' ...")
        story_output = run_news_story_pipeline(req.query)
        print("✅ Story generated successfully.")

        return {
            "status": "success",
            "query": req.query,
            "category" : req.categories,
            "length": len(data.get("results", [])),
            "results" : data.get("results" , []),
            "story": story_output
        }
    except requests.exceptions.RequestException as e:
        print(f"Error fetching from SearXNG {e}")
        return {
            "status": "error",
            "message": str(e)
        }
    



@app.post("/news")
def fetchNewsFromNewsOrg(req : NewsRequest):
    print("Searching the news…")
    start_time = time.time()

    # 1) run scraper (will create or update the JSONL)
    try:
        data = list(read_jsonl(OUTPUT_DIR_NEWS_1))

        filtered = [
        row for row in data
        if isinstance(row, dict) and row.get("search_query", "").lower() == req.topic.lower()
    ]

        data_for_milvus = {
            "query": req.topic,
            "results" : filtered
        }
        print(data_for_milvus.get("query"))

        # 3) Store in Milvus
        # store_news_in_milvus(data_for_milvus)

        # 4) Generate story
        topic = data_for_milvus.get("query")
        print(f"🧠 Generating story for topic '{topic}' ...")
        story_output = run_news_story_pipeline(topic, req)
        print("✅ Story generated successfully.")
        end_time = time.time()
        time_taken = round(end_time - start_time, 2)


        return {
            "status": "success", 
            "count": len(data), 
            "results": filtered,
            "story" : story_output,
            "time_taken" : time_taken
        }
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail=str(e))




    