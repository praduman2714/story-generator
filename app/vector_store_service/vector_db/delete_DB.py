import os
import sys

# --- Ensure project root is on sys.path ---
# This allows "from app..." imports to work even when running inside subfolders.
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../")))

from pymilvus import utility
from app.vector_store_service.vector_db.milvus_client import (
    get_milvus_connection,
    create_collection_if_not_exists,
)
from app.vector_store_service.config import MILVUS_COLLECTION

# --- Main script ---
if __name__ == "__main__":
    print("🔗 Connecting to Milvus...")
    get_milvus_connection()

    if utility.has_collection(MILVUS_COLLECTION):
        print(f"🗑 Dropping existing Milvus collection: {MILVUS_COLLECTION}")
        utility.drop_collection(MILVUS_COLLECTION)
        print("✅ Collection dropped successfully.")
    else:
        print(f"ℹ️ Collection '{MILVUS_COLLECTION}' does not exist — nothing to delete.")

    print("🧱 Recreating Milvus collection with updated schema...")
    create_collection_if_not_exists(embedding_dim=4096)
    print("✅ Milvus collection recreated successfully.")
