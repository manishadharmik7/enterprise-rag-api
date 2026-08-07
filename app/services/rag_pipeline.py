from app.services.retrieval import retrieve_documents
from app.services.llm import get_llm
from app.services.memory import format_history, save_message

def generate_answer(session_id: str, query: str) -> dict:
    """
    Generate an answer using Retrieval-Augmented Generation
    with conversation memory.
    """

    history = format_history(session_id)

    documents = retrieve_documents(query)

    seen = set()
    sources = []

    for doc in documents:
        source_name = doc.metadata["source"]
        page_number = doc.metadata["page"] + 1

        if (source_name, page_number) not in seen:
            seen.add((source_name, page_number))

            sources.append({
                "source": source_name,
                "page": page_number
            })

    llm = get_llm()

    context = "\n\n".join(
        doc.page_content for doc in documents
    )

    prompt = f"""
    You are an Enterprise AI Knowledge Assistant.

    Answer the user's question using the provided context
    and conversation history.

    If the answer is not present in the context, respond with:
    "I don't know based on the provided documents."

    Conversation History:
    {history}

    Context:
    {context}

    Question:
    {query}

    Answer:
    """

    response = llm.invoke(prompt)

    save_message(session_id, "user", query)
    save_message(session_id, "assistant", response.content)

    return {
        "answer": response.content,
        "sources": sources
    }

def generate_stream(session_id: str, query: str):

    history = format_history(session_id)

    documents = retrieve_documents(query)

    context = "\n\n".join(
        doc.page_content for doc in documents
    )

    llm = get_llm()

    prompt = f"""
    You are an Enterprise AI Knowledge Assistant.

    Answer the user's question using the provided context
    and conversation history.

    If the answer is not present in the context, respond with:
    "I don't know based on the provided documents."

    Conversation History:
    {history}

    Context:
    {context}

    Question:
    {query}

    Answer:
    """

    full_response = ""

    for chunk in llm.stream(prompt):

        content = chunk.content

        if content:
            full_response += content
            yield content

    save_message(session_id, "user", query)
    save_message(session_id, "assistant", full_response)
