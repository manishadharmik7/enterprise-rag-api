# Enterprise Agentic RAG API

A RAG API for asking questions over PDF documents. It uses hybrid search (vector + BM25) and returns answers with source and page citations. It also supports conversation memory and streaming responses.

## 🚀 Features

- PDF upload with validation (file type, real PDF content, size limit, safe file names)
- Automatic ingestion: load → chunk → embed → store
- Re-uploading a document replaces its old chunks (no duplicates)
- **Hybrid retrieval:** semantic vector search + BM25 keyword search, merged with Reciprocal Rank Fusion (RRF)
- Groq LLM with a grounded prompt ("I don't know" when the answer is not in the documents)
- Source & page citations
- Document list (pages + chunks) & delete APIs
- Session-based conversation memory (recent messages only)
- Streaming responses
- Models and DB clients loaded once and reused
- Offline pytest suite (19 tests, no API key needed)

## 🏗️ RAG Flow

```text
PDF → Load → Chunk → Embed → ChromaDB
                              ↓
User Query → Vector search + BM25 → RRF → Context + Memory → Groq LLM
                                              ↓
                                  Answer + Sources
```

## 🛠️ Tech Stack

**Python · FastAPI · LangChain · ChromaDB · Hugging Face · rank-bm25 · Groq · Pydantic · Pytest · uv**

## 📂 Project Structure

```text
enterprise-agentic-rag/
├── app/
│   ├── api/
│   ├── config/
│   ├── models/
│   ├── services/
│   └── utils/
├── test/
├── main.py
├── pyproject.toml
├── requirements.txt
└── README.md
```

## 🔌 APIs

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/documents/upload` | Upload & index PDF |
| GET | `/documents` | List documents |
| DELETE | `/documents/{document_name}` | Delete document |
| POST | `/query` | RAG question answering |
| POST | `/query/stream` | Streaming RAG response (sources at the end) |
| GET | `/health` | Health check |

Swagger:

```text
http://127.0.0.1:8000/docs
```

## 🔎 Why Hybrid Search?

With vector search alone, the question *"What is RAG?"* retrieved a food-recipe PDF because it mentions "Ragi" (similar embedding). BM25 matches exact words, and RRF ranks a chunk highest when **both** searches agree, so the system now correctly answers "I don't know" for that question.

## 💬 Conversation Memory

Uses `session_id` to keep conversation history, so follow-up questions work. Only the last 10 messages are sent to the LLM, to stay within the context window. Memory is in-process (lost on restart). A production version would use Redis or Postgres.

## ⚡ Streaming

Uses LangChain's LLM streaming with FastAPI `StreamingResponse` so responses can be sent to the client incrementally.

## ▶️ Run Locally

```bash
git clone https://github.com/manishadharmik7/enterprise-agentic-rag.git
cd enterprise-agentic-rag

python -m venv .venv
.venv\Scripts\activate

pip install -r requirements.txt

uvicorn main:app --reload
```

Or with uv:

```bash
uv sync
uv run uvicorn main:app --reload
```

Create a `.env` file using `.env.example` and add your Groq API key. Optionally set `LLM_MODEL` (default: `openai/gpt-oss-20b`).

## 🧪 Tests

```bash
pytest
```

The tests run offline: the LLM and vector store are replaced with fakes. They cover chunking, memory, RRF fusion, citations, the prompt, upload validation (including path traversal), and error handling.

## 🔮 Next Improvements

- Metadata filtering
- Reranking (cross-encoder)
- Query rewriting
- LangGraph agent workflow
- Evaluation & observability
- PostgreSQL / Redis memory
- Docker
- AWS deployment

## 👩‍💻 Author

**Manisha Dharmik**
