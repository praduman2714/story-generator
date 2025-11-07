from pymilvus import connections, Collection

connections.connect(
    alias="default",
    host="10.10.110.25",
    port=32090
)

collection = Collection("biomedical_embeddings")
collection.load()

# Fetch some sample records
results = collection.query(
    expr="topic == 'malaria'",
    output_fields=["id", "topic", "source", "url", "text"]
)

for r in results[:5]:
    print(r)
