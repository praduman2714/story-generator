from langchain_ollama import OllamaEmbeddings
import numpy as np

from app.vector_store_service.config import EMBED_MODEL
# from ..config import EMBED_MODEL

# Initialize Ollama embedding model via LangChain
ollama_embedder = OllamaEmbeddings(model=EMBED_MODEL)

def generate_embedding(text: str):
    """
    Generate embeddings using LangChain's OllamaEmbeddings wrapper.
    """
    if not text or not text.strip():
        return None

    try:
        # LangChain returns a Python list (vector)
        vector = ollama_embedder.embed_query(text)
        return np.array(vector, dtype=np.float32)
    except Exception as e:
        print(f"⚠️ Embedding generation failed: {e}")
        return None
