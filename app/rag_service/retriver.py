from pymilvus import connections, Collection
from langchain_ollama import OllamaEmbeddings
from .config import MILVUS_HOST, MILVUS_PORT, MILVUS_COLLECTION, EMBED_MODEL, TOP_K

# Initialize embedding model
embedder = OllamaEmbeddings(model=EMBED_MODEL)

def get_milvus_collection():
    connections.connect(alias="default", host=MILVUS_HOST, port=MILVUS_PORT)
    return Collection(MILVUS_COLLECTION)

def retrieve_similar_docs(query: str):
    """Perform similarity search in Milvus."""
    embedding = embedder.embed_query(query)
    collection = get_milvus_collection()

    results = collection.search(
        data=[embedding],
        anns_field="embedding",
        param={"metric_type": "COSINE", "params": {"nprobe": 16}},
        limit=TOP_K,
        output_fields=["topic", "source", "url", "text"]
    )

    retrieved_docs = []
    for hits in results:
        for h in hits:
            retrieved_docs.append({
                "text": h.entity.get("text"),
                "source": h.entity.get("source"),
                "url": h.entity.get("url"),
                "score": h.distance
            })
    return retrieved_docs
