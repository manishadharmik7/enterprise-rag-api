from app.services.ingestion import load_pdf

documents = load_pdf("uploads/resume.pdf")

print(f"Total Pages: {len(documents)}")

print("\nFirst Page Content:\n")
print(documents[0].page_content[:500])

print("\nMetadata:\n")
print(documents[0].metadata)