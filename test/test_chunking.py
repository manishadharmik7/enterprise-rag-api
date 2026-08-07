from app.services.ingestion import load_pdf
from app.services.chunking import split_documents

documents = load_pdf("uploads/resume.pdf")

chunks = split_documents(documents)

print(f"Original Documents: {len(documents)}")
print(f"Total Chunks: {len(chunks)}")

print("\nFirst Chunk:\n")
print(chunks[0].page_content)

print("\nMetadata:\n")
print(chunks[0].metadata)