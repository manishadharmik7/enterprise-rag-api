def get_history(session_id: str):

    return conversation_store.get(session_id, [])


conversation_store = {}

def save_message(session_id: str, role: str, content: str):

    if session_id not in conversation_store:
        conversation_store[session_id] = []

    conversation_store[session_id].append(
        {
            "role": role,
            "content": content
        }
    )

def format_history(session_id: str):

    history = get_history(session_id)

    formatted_history = ""

    for message in history:

        formatted_history += (
            f"{message['role'].capitalize()}: "
            f"{message['content']}\n"
        )

    return formatted_history