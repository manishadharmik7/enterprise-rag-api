from app.services.rag_pipeline import generate_answer

query = "What vector databases have I worked with?"

answer = generate_answer(query)

print("Question:")
print(query)

print("\nAnswer:")
print(answer)