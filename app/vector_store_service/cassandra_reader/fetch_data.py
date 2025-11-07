import os
import sys
# Add absolute path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from cassandra.cluster import Cluster
from cassandra.auth import PlainTextAuthProvider
from config import CASSANDRA_HOST, CASSANDRA_PORT, CASSANDRA_USERNAME, CASSANDRA_PASSWORD, CASSANDRA_KEYSPACE

def get_cassandra_session():
    auth_provider = PlainTextAuthProvider(
        username=CASSANDRA_USERNAME,
        password=CASSANDRA_PASSWORD
    )
    cluster = Cluster([CASSANDRA_HOST], port=CASSANDRA_PORT, auth_provider=auth_provider)
    session = cluster.connect(CASSANDRA_KEYSPACE)
    return session

def fetch_records(topic: str):
    session = get_cassandra_session()
    query = "SELECT source, topic, title, summary, url FROM biomed_data WHERE topic=%s"
    rows = session.execute(query, [topic])
    return list(rows)
