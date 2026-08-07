from app.services.retrieval import retrieve_documents

query = "What is my Name"

results = retrieve_documents(query)

print(f"\nQuery: {query}")
print(f"\nRetrieved {len(results)} Documents\n")

for i, doc in enumerate(results, start=1):
    print("=" * 60)
    print(f"Result {i}")
    print("=" * 60)
    print(doc.page_content[:300])   # First 300 characters
    print("\nMetadata:")
    print(doc.metadata)
    print()