from app.config.settings import MAX_HISTORY_MESSAGES

# In-memory store: session_id -> list of messages.
# Limitation: lost on restart and not shared between server workers.
# A production version would use Redis or Postgres.
conversation_store: dict[str, list[dict]] = {}


def get_history(session_id: str) -> list[dict]:
    return conversation_store.get(session_id, [])


def save_message(session_id: str, role: str, content: str) -> None:
    conversation_store.setdefault(session_id, []).append(
        {"role": role, "content": content}
    )


def format_history(session_id: str) -> str:
    """
    Format only the most recent messages, so long chats
    don't exceed the LLM's context window.
    """
    recent = get_history(session_id)[-MAX_HISTORY_MESSAGES:]

    return "".join(
        f"{message['role'].capitalize()}: {message['content']}\n"
        for message in recent
    )
