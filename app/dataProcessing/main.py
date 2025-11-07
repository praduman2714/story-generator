import json
import os
import sys
from .cassandra_service.cassandra_client import get_cassandra_session, insert_record
from .normalize import normalize_record

FETCHED_DIR = os.getenv("FETCH_OUTPUT_DIR", "/tmp/ingest")

def process_and_store(topic: str):
    """Read the NDJSON file for a topic and insert each record into Cassandra."""
    file_path = os.path.join(FETCHED_DIR, f"{topic}.ndjson")
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"No fetched data for topic: {topic}\nExpected file: {file_path}")

    session = get_cassandra_session()
    print(f"Connected to Cassandra, inserting data for topic '{topic}'...")
    count = 0

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            try:
                record = json.loads(line.strip())
                normalized = normalize_record(record)
                insert_record(session, normalized)
                count += 1
            except json.JSONDecodeError:
                print(f"⚠️ Skipping invalid JSON line: {line[:80]}...")
            except Exception as e:
                print(f"⚠️ Error inserting record: {e}")

    print(f"✅ Stored {count} records for topic '{topic}' successfully.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py <topic>")
        sys.exit(1)

    topic = sys.argv[1]
    process_and_store(topic)
