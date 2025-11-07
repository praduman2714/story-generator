import os
from dotenv import load_dotenv

load_dotenv()

# Milvus
MILVUS_HOST = os.getenv("MILVUS_HOST", "10.10.110.25")
MILVUS_PORT = os.getenv("MILVUS_PORT", "32090")
MILVUS_COLLECTION = os.getenv("MILVUS_COLLECTION", "biomedical_embeddings")

# Embedding model for query
EMBED_MODEL = os.getenv("EMBED_MODEL", "qwen3-embedding:latest")

# Story generation model (medical LLM)
LLM_MODEL = os.getenv("OLLAMA_MODEL", "thewindmom/llama3-med42-70b:latest")

# Retrieval configs
TOP_K = int(os.getenv("TOP_K", 20))
RERANK_K = int(os.getenv("RERANK_K", 5))
