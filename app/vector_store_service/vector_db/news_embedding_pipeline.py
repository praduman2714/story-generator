import uuid
import json
from langchain.text_splitter import RecursiveCharacterTextSplitter

from app.vector_store_service.vector_db.vectore_store import delete_old_embeddings, insert_vectors
from ..embedding_engine.text_prepocessor import preprocess_text
from ..embedding_engine.embedder import generate_embedding

# Milvus constraints
MAX_VARCHAR = 32000
FINAL_LIMIT = 30000

# LangChain splitter configuration
CHUNK_SIZE = 2000
CHUNK_OVERLAP = 500

# Initialize once (more efficient)
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP,
    length_function=len,
    separators=["\n\n", "\n", ". ", " ", ""]
)


def store_news_in_milvus(news_response: dict):
    """Process fetched news and store embeddings + metadata into Milvus."""
    topic = news_response.get("query", "unknown")
    results = news_response.get("results", [])

    if not isinstance(results, list) or not results:
        print("⚠️ No news articles found in the response.")
        return

    print(f"📰 Processing {len(results)} news articles for topic '{topic}'...")

    # Clear old embeddings for the same topic
    # try:
    #     # delete_old_embeddings(topic)
    # except Exception as e:
    #     print(f"⚠️ Failed to delete old embeddings: {e}")
    # print("Deleted")
    docs = []
    for item in results:
        if not isinstance(item, dict):
            continue

        # Combine relevant text fields
        title = item.get("title") or item.get("fetched_title") or ""
        description = item.get("description", "")
        summary = item.get("summary", "")
        content = item.get("content", "")
        raw_text = "\n\n".join([t for t in [title, description, summary, content] if t]).strip()

        # Fallback: any available string fields
        if not raw_text:
            buf = [v.strip() for k, v in item.items() if isinstance(v, str) and v.strip()]
            raw_text = "\n\n".join(buf).strip()
        if not raw_text:
            continue

        # Clean text
        pre_text = preprocess_text(raw_text) or raw_text

        # ✅ Use LangChain splitter instead of custom chunker
        chunks = text_splitter.split_text(pre_text)
        if not chunks:
            chunks = [pre_text]

        # Metadata & timeline
        base_id = item.get("id") or str(uuid.uuid4())
        source_val = item.get("source")
        if isinstance(source_val, dict):
            source_val = source_val.get("name") or "unknown"
        source_val = source_val or item.get("engine") or "unknown"

        timeline = item.get("timeline_dates", [])
        if isinstance(timeline, list):
            timeline = ", ".join(str(x) for x in timeline)

        metadata = {
            "summary": item.get("summary"),
            "published_at": item.get("published_at"),
            "locations": item.get("locations"),
            "entities": item.get("entities"),
        }
        print("metadata")
        # Generate embeddings for each chunk
        for idx, ch in enumerate(chunks):
            ch = ch.strip()[:FINAL_LIMIT]
            emb = generate_embedding(ch)
            if emb is None:
                continue

            docs.append({
                "id": f"{base_id}::c{idx:03d}",
                "text": ch,
                "embedding": emb,
                "topic": topic,
                "source": source_val,
                "url": item.get("url", ""),
                "timeLine": timeline,
                "metadata": json.dumps(metadata)
            })

    if not docs:
        print("⚠️ No valid news items for embedding.")
        return

    print(f"💾 Storing {len(docs)} news embeddings into Milvus...")
    inserted = insert_vectors(docs)
    print(f"✅ {inserted} news embeddings stored successfully in Milvus.")
