import json
from datetime import datetime, timezone, time
from pymilvus import connections, Collection
from langchain_ollama import OllamaEmbeddings
from sentence_transformers import CrossEncoder
from ..config import MILVUS_HOST, MILVUS_PORT, MILVUS_COLLECTION, EMBED_MODEL, TOP_K

# Embedding + Reranker
embedder = OllamaEmbeddings(model=EMBED_MODEL)
reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

def get_milvus_collection() -> Collection:
    connections.connect(alias="default", host=MILVUS_HOST, port=MILVUS_PORT)
    col = Collection(MILVUS_COLLECTION)
    try:
        col.load()
    except Exception as e:
        print(f"⚠️ Could not load collection: {e}")
    return col

def _existing_fields(col: Collection):
    return {f.name for f in col.schema.fields}

def retrieve_similar_news(query: str, from_date: datetime = None, to_date: datetime = None):
    emb = embedder.embed_query(query)
    col = get_milvus_collection()

    desired = ["topic", "source", "url", "text", "timeLine", "metadata"]
    out_fields = [f for f in desired if f in _existing_fields(col)]

    # --- Milvus search (over-fetch for reranking)
    res = col.search(
        data=[emb],
        anns_field="embedding",
        param={"metric_type": "COSINE", "params": {"nprobe": 128}},
        limit=TOP_K * 6,     # fetch more → rerank → trim
        output_fields=out_fields
    )

    docs = []
    for hits in res:
        for h in hits:
            e = h.entity
            meta_raw = e.get("metadata", "{}")

            try:
                meta = json.loads(meta_raw)
            except:
                meta = {}

            published_str = meta.get("published_at")
            published_dt = None
            if published_str:
                try:
                    published_dt = datetime.strptime(
                        published_str, "%Y-%m-%dT%H:%M:%SZ"
                    ).replace(tzinfo=timezone.utc)
                except:
                    pass

            # ✅ Proper date range filtering
            if from_date:
                from_dt = datetime.combine(from_date, time.min).replace(tzinfo=timezone.utc)
                if published_dt and published_dt < from_dt:
                    continue

            if to_date:
                to_dt = datetime.combine(to_date, time.max).replace(tzinfo=timezone.utc)
                if published_dt and published_dt > to_dt:
                    continue

            docs.append({
                "text": e.get("text", ""),
                "topic": e.get("topic", ""),
                "source": e.get("source", ""),
                "url": e.get("url", ""),
                "timeLine": e.get("timeLine", []) or meta.get("timeline", []),
                "summary": meta.get("summary", ""),
                "published_at": published_str or "",
                "locations": meta.get("locations", []),
                "score": float(h.distance),
            })

    if not docs:
        print(f"⚠️ No Milvus results for '{query}' after filters.")
        return []

    print(f"📄 Retrieved {len(docs)} docs before reranking")

    # --- Rerank
    pairs = [(query, d["text"]) for d in docs]
    rerank_scores = reranker.predict(pairs)

    for i, d in enumerate(docs):
        d["rerank_score"] = float(rerank_scores[i])

    # ✅ Sort by rerank score (descending)
    docs = sorted(docs, key=lambda x: x["rerank_score"], reverse=True)

    # ✅ Trim to top-K final results
    docs = docs[:TOP_K]

    print(f"🏅 Returning top {TOP_K} docs after reranking")
    return docs
