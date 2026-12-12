import os
from dotenv import load_dotenv

# Load Environment Variables
load_dotenv()

# Embedding Configuration
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Text Chunking
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# Vector Database
VECTOR_DB_PATH = "./vector_db"
CHROMA_COLLECTION_NAME = "enterprise_documents"
TOP_K_RESULTS = 3

# Uploads
UPLOAD_DIR = "uploads"
MAX_UPLOAD_SIZE_MB = 20

# Conversation memory: how many past messages are sent to the LLM
MAX_HISTORY_MESSAGES = 10

# LLM
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")
