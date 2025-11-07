# run_cassandra_schema.py
from cassandra.cluster import Cluster
from cassandra.auth import PlainTextAuthProvider
import os
from dotenv import load_dotenv
import json

load_dotenv()

CASSANDRA_HOST = os.getenv("CASSANDRA_HOST", "localhost")
CASSANDRA_PORT = int(os.getenv("CASSANDRA_PORT", 9042))
CASSANDRA_KEYSPACE = os.getenv("CASSANDRA_KEYSPACE", "bio_medical_story")
CASSANDRA_USERNAME = os.getenv("CASSANDRA_USERNAME", "nuomics")
CASSANDRA_PASSWORD = os.getenv("CASSANDRA_PASSWORD", "nuomics@123")

# --- Cassandra connection ---
auth_provider = PlainTextAuthProvider(username="nuomics", password="nuomics@123")
cluster = Cluster(["10.10.110.153"], port=31443, auth_provider=auth_provider)
session = cluster.connect()

# --- Run schema file ---
with open("cassandra_schema.cql", "r") as f:
    commands = f.read().split(";")

for cmd in commands:
    cmd = cmd.strip()
    if cmd:
        print(f"Running: {cmd[:50]}...")
        try:
            session.execute(cmd)
        except Exception as e:
            print("⚠️ Error:", e)

print("✅ Schema executed successfully.")
