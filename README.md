# Enterprise Agentic RAG API

A production-style RAG API for asking questions over PDF documents, with source citations, conversation memory, and streaming responses.

## 🚀 Features

- PDF upload & automatic ingestion
- Recursive text chunking
- Hugging Face embeddings
- ChromaDB vector search
- Groq LLM
- Source & page citations
- Document list & delete APIs
- Session-based conversation memory
- Streaming responses
- FastAPI + Swagger
- Modular service architecture
- Basic unit tests

## 🏗️ RAG Flow

```text
PDF → Load → Chunk → Embed → ChromaDB
                              ↓
User Query → Retrieve → Context + Memory → Groq LLM
                                              ↓
                                  Answer + Sources
```

## 🛠️ Tech Stack

**Python · FastAPI · LangChain · ChromaDB · Hugging Face · Groq · Pydantic · Pytest**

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
| POST | `/query/stream` | Streaming RAG response |

Swagger:

```text
http://127.0.0.1:8000/docs
```

## 💬 Conversation Memory

Uses `session_id` to maintain conversation history, allowing follow-up questions to use previous context.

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

Create a `.env` file using `.env.example` and add your Groq API key.

## 🧪 Tests

```bash
pytest
```

## 🔮 Next Improvements

- Multi-document retrieval
- Metadata filtering
- Hybrid Search (BM25 + Vector)
- Reranking
- Query rewriting
- LangGraph agent workflow
- Evaluation & observability
- PostgreSQL / Redis memory
- Docker
- AWS deployment

## 👩‍💻 Author

**Manisha Dharmik**
