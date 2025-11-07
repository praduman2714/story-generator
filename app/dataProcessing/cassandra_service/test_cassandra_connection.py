from cassandra_client import get_cassandra_session

if __name__ == "__main__":
    try:
        session = get_cassandra_session()
        print("✅ Cassandra connection successful.")
        rows = session.execute("SELECT keyspace_name FROM system_schema.keyspaces;")
        for row in rows:
            print("Available keyspace:", row["keyspace_name"])
    except Exception as e:
        print("❌ Cassandra connection failed:", e)
