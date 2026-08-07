from app.services.llm import get_llm

# Load the LLM
llm = get_llm()

# Send a simple prompt
response = llm.invoke("Say hello in one sentence.")

print("LLM Response:")
print(response.content)