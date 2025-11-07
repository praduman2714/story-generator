import os
from dotenv import load_dotenv

load_dotenv()

# Cassandra
CASSANDRA_HOST = os.getenv("CASSANDRA_HOST", "10.10.110.153")
CASSANDRA_PORT = int(os.getenv("CASSANDRA_PORT", 31443))
CASSANDRA_KEYSPACE = os.getenv("CASSANDRA_KEYSPACE", "bio_medical_story")
CASSANDRA_USERNAME = os.getenv("CASSANDRA_USERNAME", "nuomics")
CASSANDRA_PASSWORD = os.getenv("CASSANDRA_PASSWORD", "nuomics@123")

# Ollama
EMBED_MODEL = os.getenv("EMBED_MODEL", "qwen3-embedding:latest")

# Milvus
MILVUS_HOST = os.getenv("MILVUS_HOST", "10.10.110.25")
MILVUS_PORT = os.getenv("MILVUS_PORT", "32090")
MILVUS_COLLECTION = os.getenv("MILVUS_COLLECTION", "biomedical_embeddings")
