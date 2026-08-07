from app.services.ingestion import load_pdf
from app.services.chunking import split_documents
from app.services.vectorstore import create_vector_store

documents = load_pdf("uploads/resume.pdf")
print(f"Loaded Pages: {len(documents)}")

chunked_documents = split_documents(documents)
print(f"Total Chunks: {len(chunked_documents)}")

vector_store = create_vector_store(chunked_documents)

print("\n✅ Vector Store Created Successfully!")
print(f"Collection Name: enterprise_documents")