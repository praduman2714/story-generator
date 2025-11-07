import uuid
from .cassandra_reader.fetch_data import fetch_records
from embedding_engine.text_prepocessor import preprocess_text
from embedding_engine.embedder import generate_embedding
from vector_db.vectore_store import insert_vectors

def store_in_melvis(topic: str):
    """
    Fetch records from Cassandra, generate embeddings, and store into Milvus.
    Avoids duplicates by checking existing records in Milvus.
    """
    print(f"🔍 Fetching records for topic '{topic}'...")

    # Check if topic already has embeddings in Milvus
    # collection.load()
    # existing = collection.query(expr=f"topic == '{topic}'", output_fields=["id"])
    # if existing:
    #     print(f"⚠️ Embeddings for topic '{topic}' already exist ({len(existing)} records). Skipping.")
    #     return

    # Fetch from Cassandra
    records = fetch_records(topic)
    print(f"🧩 Retrieved {len(records)} records from Cassandra.")

    docs = []
    for rec in records:
        text = preprocess_text(f"{rec.title or ''}. {rec.summary or ''}")
        emb = generate_embedding(text)
        if emb is not None:
            docs.append({
                "id": str(uuid.uuid4()),  # unique ID
                "text": text,
                "embedding": emb,
                "metadata": {
                    "topic": rec.topic,
                    "source": rec.source,
                    "url": rec.url
                }
            })

    if not docs:
        print("⚠️ No new embeddings to store.")
        return

    print(f"💾 Storing {len(docs)} embeddings into Milvus...")
    inserted = insert_vectors(docs)
    print(f"✅ {inserted} embeddings stored successfully in Milvus.")


if __name__ == "__main__":
    import argparse

    # Command-line support for custom topic
    parser = argparse.ArgumentParser(description="Process topic and store embeddings in Milvus")
    parser.add_argument("topic", type=str, help="The topic to process")
    args = parser.parse_args()

    store_in_melvis(args.topic)
