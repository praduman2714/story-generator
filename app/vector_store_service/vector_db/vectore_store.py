import json
from pymilvus import Collection
# from vector_db.milvus_client import get_milvus_connection, create_collection_if_not_exists
from app.vector_store_service.vector_db.milvus_client import create_collection_if_not_exists, get_milvus_connection
from app.vector_store_service.config import MILVUS_COLLECTION

def insert_vectors(vectors, batch_size=500):
    """Insert embedding records into Milvus in safe batches (avoid gRPC message limit)."""
    get_milvus_connection()
    collection = create_collection_if_not_exists()

    if not vectors:
        print("⚠️ No vectors to insert.")
        return 0

    total_inserted = 0
    total_batches = (len(vectors) + batch_size - 1) // batch_size

    for i in range(0, len(vectors), batch_size):
        batch = vectors[i:i + batch_size]
        data = [
            [v["id"] for v in batch],
            [v["topic"] for v in batch],
            [v["source"] for v in batch],
            [v["url"] for v in batch],
            [v["text"] for v in batch],
            [v["embedding"].tolist() for v in batch],
            [
                v["timeLine"][:65535] if isinstance(v["timeLine"], str)
                else ", ".join(map(str, v["timeLine"]))[:65535]
                for v in batch
            ],
            [
                json.dumps(v.get("metadata", {}))[:65535]
                if not isinstance(v.get("metadata"), str)
                else v.get("metadata")[:65535]
                for v in batch
            ],
        ]

        try:
            collection.insert(data)
            collection.flush()
            total_inserted += len(batch)
            print(f"✅ Inserted batch {i//batch_size + 1}/{total_batches} ({len(batch)} vectors)")
        except Exception as e:
            print(f"⚠️ Failed to insert batch {i//batch_size + 1}/{total_batches}: {e}")

    print(f"✅ Total {total_inserted} vectors inserted into '{MILVUS_COLLECTION}' successfully.")
    return total_inserted

def search_vectors(query_embedding, top_k=5):
    """Perform similarity search in Milvus."""
    get_milvus_connection()
    collection = Collection(MILVUS_COLLECTION)
    results = collection.search(
        data=[query_embedding.tolist()],
        anns_field="embedding",
        param={"metric_type": "COSINE", "params": {"nprobe": 16}},
        limit=top_k,
        output_fields=["topic", "source", "url", "text"]
    )
    return results

def delete_old_embeddings(topic: str):
    """Delete existing embeddings for the given topic before inserting new ones."""
    get_milvus_connection()
    collection = Collection(MILVUS_COLLECTION)
    collection.load()
    try:
        expr = f"topic == '{topic}'"
        res = collection.delete(expr)
        collection.flush()
        print(f"🗑 Deleted old embeddings for topic '{topic}' before inserting new data.")
        return res
    except Exception as e:
        print(f"⚠️ Failed to delete old embeddings for topic '{topic}': {e}")
        return None

