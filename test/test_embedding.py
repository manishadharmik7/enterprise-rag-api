from app.services.embeddings import get_embedding_model

# Load embedding model
embedding_model = get_embedding_model()

# Sample text
text = "Employees can work remotely two days a week."

# Generate embedding
embedding = embedding_model.embed_query(text)

print(f"Embedding Dimension: {len(embedding)}")
print("\nFirst 10 Values:")
print(embedding[:10])

# import os

# print("Running:", os.path.abspath(__file__))