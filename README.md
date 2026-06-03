# Social RAG

A full-stack Retrieval-Augmented Generation system. Upload your LinkedIn, Twitter, or Instagram exports and chat with them using semantic search + GPT-4o-mini.

---

## Quick Start

**Backend**
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env        # add your API key
uvicorn app.main:app --reload
```

**Frontend**
```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Upload a file from `sample_data/`, then ask questions.

---

## Architecture

### 1. Key Decisions

**ChromaDB as vector store** — Zero-config, runs in-process, persists to disk (`./chroma_db`). No Docker required. `upsert()` makes re-ingestion safe. The `store.py` wrapper abstracts the client so swapping to Qdrant or pgvector is a single-file change.

**BaseParser ABC** — Each platform (LinkedIn CSV, Twitter JSON, Instagram JSON) is a subclass of `BaseParser` registered in a list. A `get_parser(filename)` function picks the right one by filename pattern. Adding a 4th platform means creating one new file and appending one line to the registry — no changes to the ingestion pipeline.

**Content-aware chunking** — Rather than naive character splitting, `chunker.py` applies three strategies based on content length: short posts stay as a single chunk, medium posts split on paragraph boundaries (`\n\n`), and long posts additionally split on sentence boundaries. This preserves semantic coherence.

**SHA-256 dedup + async batched embedding** — Every chunk is keyed by `SHA-256(content)`. Before any embedding API call, the pipeline checks ChromaDB for existing IDs and skips them. Embedding runs in async batches (100 chunks/batch, 5 concurrent) — safe on free-tier rate limits, and orders of magnitude faster than sequential calls.

### 2. Bottleneck at 10× Volume

At 10× the current load, two components become bottlenecks:

- **ChromaDB** — its HNSW index is single-node and in-process. Query latency degrades past ~1M vectors, and concurrent writes aren't supported.
- **OpenAI embedding rate limits** — even with async batching, free-tier RPM/TPM caps will cause 429s during large ingestion jobs.

Fix: replace ChromaDB with a Qdrant cluster (scales horizontally) and move ingestion to an async task queue (ARQ or Celery) so the HTTP endpoint returns immediately and embedding happens in a worker.

### 3. Conscious Cuts

- **No authentication** — single-user, local only. Adding auth would require a user model, session management, and per-user ChromaDB collections.
- **Synchronous ingestion** — the `/ingest` endpoint blocks until embedding is complete. Fine for small files; breaks for large exports (10k+ posts).
- **No re-ranking** — results are pure cosine similarity. A cross-encoder re-ranker (Cohere Rerank, or a local model) would improve answer quality.
- **No hybrid search** — BM25 + vector search (Weaviate-style) would handle keyword lookups better than dense vectors alone.

### 4. 10× Rethink

| Component | Now | At 10× Scale |
|---|---|---|
| Vector store | ChromaDB (in-process) | Qdrant distributed cluster |
| Ingestion | Sync FastAPI endpoint | Async task queue (ARQ/Celery) + worker |
| Retrieval | Dense cosine search | BM25 + vector hybrid search |
| Ranking | None | Cross-encoder re-ranker |
| Embedding | Batched async OpenAI | Batched + cached; consider local model for cost |

---

## Data Flow

```
Upload → Parser → Chunker → SHA-256 Dedup → Async Embedder → ChromaDB
                                                                    ↑↓
User Query → Embed Query → Cosine Search (top-8) → GPT-4o-mini stream → React UI
```

---

## Project Structure

```
backend/app/
├── main.py                 # FastAPI app + CORS
├── api/
│   ├── ingest.py           # POST /ingest
│   └── chat.py             # GET /chat (SSE)
├── ingestion/
│   ├── base.py             # BaseParser ABC + ContentItem
│   ├── linkedin.py         # CSV parser
│   ├── twitter.py          # JSON parser
│   └── instagram.py        # JSON parser
├── vectorstore/
│   ├── chunker.py          # Content-aware chunking
│   ├── embedder.py         # Async batched embeddings
│   └── store.py            # ChromaDB wrapper
└── rag/
    └── chain.py            # Retrieve → prompt → stream

frontend/src/components/
├── FileUpload.tsx          # Drag-drop uploader
├── ChatInterface.tsx       # SSE consumer + message list
└── Message.tsx             # Text + collapsible source citations

sample_data/
├── linkedin_posts.csv
├── twitter_data.json
└── instagram_data.json
```

---

## Environment Variables

```
OPENAI_API_KEY=your_key
OPENAI_BASE_URL=https://api.freemodel.dev   # or https://api.openai.com/v1
```
