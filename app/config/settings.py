import os
from dotenv import load_dotenv

# Load Environment Variables
load_dotenv()

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# LLM Configuration
# LLM_MODEL = "gpt-4o-mini"

# Embedding Configuration
EMBEDDING_MODEL = "text-embedding-3-small"

# Text Chunking
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# Vector Database
VECTOR_DB_PATH = "./vector_db"

CHROMA_COLLECTION_NAME = "enterprise_documents"
TOP_K_RESULTS = 3

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.1-8b-instant")