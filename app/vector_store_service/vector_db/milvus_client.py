from pymilvus import connections, utility, FieldSchema, CollectionSchema, DataType, Collection
from app.vector_store_service.config import MILVUS_COLLECTION, MILVUS_HOST, MILVUS_PORT

def get_milvus_connection():
    connections.connect(alias="default", host=MILVUS_HOST, port=MILVUS_PORT)
    print(f"✅ Connected to Milvus at {MILVUS_HOST}:{MILVUS_PORT}")

def create_collection_if_not_exists(embedding_dim=4096):
    """Create a Milvus collection for biomedical embeddings."""
    if utility.has_collection(MILVUS_COLLECTION):
        collection = Collection(MILVUS_COLLECTION)
        embedding_field = next((f for f in collection.schema.fields if f.name == "embedding"), None)
        if embedding_field is None:
            raise ValueError("Collection exists but 'embedding' field not found")
        if embedding_field.dim != embedding_dim:
            utility.drop_collection(MILVUS_COLLECTION)
            print(f"🗑 Dropped collection due to dim mismatch ({embedding_field.dim} != {embedding_dim})")
        else:
            print(f"ℹ️ Collection '{MILVUS_COLLECTION}' already exists with correct dim ({embedding_dim})")
            return collection

    fields = [
        FieldSchema(name="id", dtype=DataType.VARCHAR, is_primary=True, max_length=64),
        FieldSchema(name="topic", dtype=DataType.VARCHAR, max_length=100),
        FieldSchema(name="source", dtype=DataType.VARCHAR, max_length=100),
        FieldSchema(name="url", dtype=DataType.VARCHAR, max_length=500),
        FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=32768),
        FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=embedding_dim),
        FieldSchema(name="timeLine", dtype=DataType.VARCHAR, max_length=65535),
        FieldSchema(name="metadata", dtype=DataType.VARCHAR, max_length=65535)
    ]

    schema = CollectionSchema(fields=fields, description="Biomedical embeddings collection")
    collection = Collection(name=MILVUS_COLLECTION, schema=schema)
    print(f"✅ Created collection '{MILVUS_COLLECTION}' with dim={embedding_dim}")

    # Create vector index
    index_params = {
        "metric_type": "COSINE",
        "index_type": "IVF_FLAT",
        "params": {"nlist": 1024}
    }
    collection.create_index(field_name="embedding", index_params=index_params)
    print("✅ Index created on 'embedding' field")

    return collection

# Example usage
if __name__ == "__main__":
    get_milvus_connection()
    create_collection_if_not_exists(embedding_dim=4096)  # match your embedding dim
