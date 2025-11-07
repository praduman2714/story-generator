from cassandra.cluster import Cluster
from cassandra.auth import PlainTextAuthProvider
from cassandra.policies import DCAwareRoundRobinPolicy
from cassandra.query import dict_factory
import os
from dotenv import load_dotenv
import json

load_dotenv()

CASSANDRA_HOST = os.getenv("CASSANDRA_HOST", "localhost")
CASSANDRA_PORT = int(os.getenv("CASSANDRA_PORT", 9042))
CASSANDRA_KEYSPACE = os.getenv("CASSANDRA_KEYSPACE", "bio_medical_story")
CASSANDRA_USERNAME = os.getenv("CASSANDRA_USERNAME", "nuomics")
CASSANDRA_PASSWORD = os.getenv("CASSANDRA_PASSWORD", "nuomics@123")

def get_cassandra_session():
    """
    Connects to Cassandra using credentials and returns a session.
    """
    print(f"🔗 Connecting to Cassandra at {CASSANDRA_HOST}:{CASSANDRA_PORT} ...")
    auth_provider = PlainTextAuthProvider(
        username=CASSANDRA_USERNAME,
        password=CASSANDRA_PASSWORD
    )

    cluster = Cluster(
        [CASSANDRA_HOST],
        port=CASSANDRA_PORT,
        auth_provider=auth_provider,
        load_balancing_policy=DCAwareRoundRobinPolicy()
    )

    session = cluster.connect()
    session.row_factory = dict_factory

    # Switch to keyspace
    session.set_keyspace(CASSANDRA_KEYSPACE)
    print(f"✅ Connected to keyspace: {CASSANDRA_KEYSPACE}")
    return session

def insert_record(session, record):
    """
    Inserts a biomedical record into Cassandra.
    """
    query = """
    INSERT INTO biomed_data (
        source, subtype, topic, external_id, title, summary,
        published_at, country, organizations, url, raw
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    session.execute(query, (
        record.get("source"),
        record.get("subtype"),
        record.get("topic"),
        record.get("external_id"),
        record.get("title"),
        record.get("summary"),
        record.get("published_at"),
        record.get("country"),
        record.get("organizations"),
        record.get("url"),
        json.dumps(record.get("raw", {}))
    ))
