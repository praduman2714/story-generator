import requests
import sys
import os

# Add the project root to PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.schemas.news_request import NewsRequest

API_BASE = "http://localhost:7001"  # Your FastAPI URL

def fetch_biomedical_story(topic: str, limit: int = 50):
    """Call backend /fetch endpoint and return JSON response."""
    try:
        payload = {
            "topic": topic,
            "limit": limit,
            "persist": True,
            "store_in_db": True
        }
        resp = requests.post(f"{API_BASE}/fetch", json=payload, timeout=600)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        return {"error": str(e)}

def fetch_news(payload) : 
    try:
        resp = requests.post(f"{API_BASE}/fetch/news", json=payload)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        return {
            "error": str(e)
        }
    

def fetch_news_free(payload: NewsRequest) :
    try :
        resp = requests.post(f"{API_BASE}/news", json=payload)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        return {
            "error": str(e)
        }

