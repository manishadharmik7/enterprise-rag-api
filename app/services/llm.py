from functools import lru_cache

from langchain_groq import ChatGroq

from app.config.settings import GROQ_API_KEY, LLM_MODEL


@lru_cache(maxsize=1)
def get_llm() -> ChatGroq:
    """
    Create the LLM client once and reuse it.
    """
    return ChatGroq(
        api_key=GROQ_API_KEY,
        model=LLM_MODEL,
        temperature=0,
    )
