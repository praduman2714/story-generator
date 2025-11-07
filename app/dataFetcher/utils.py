import json
import os
import time
import requests
from tenacity import retry, wait_exponential, stop_after_attempt
from .config import REQUEST_TIMEOUT

class HttpError(Exception):
    pass

@retry(wait=wait_exponential(multiplier=0.5, min=1, max=8), stop=stop_after_attempt(3))
def http_get(url, headers=None, params=None):
    r = requests.get(url, headers=headers or {}, params=params or {}, timeout=REQUEST_TIMEOUT)
    if r.status_code >= 400:
        raise HttpError(f"GET {url} -> {r.status_code}: {r.text[:200]}")
    return r

def write_ndjson(records, out_path):
    with open(out_path, "w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

def iso(ts):
    # naive passthrough for already-ISO strings; add real parsing as needed
    return ts

def now_millis():
    return int(time.time() * 1000)
