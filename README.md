# clinic-rag-assistant

A FastAPI clinic management system with a RAG assistant that answers questions from clinic documents and cites its sources.

## Features

**Clinic management**
- Patients: create, list with pagination, view and update
- Appointments: book, reschedule, change status, list per patient
- Users with roles (for example Receptionist and Doctor), registration and login
- Session login for the HTML pages, with CSRF protection
- JWT access tokens and refresh tokens for the API
- Server-rendered pages with Jinja2 (home, patients, dashboards)

**RAG knowledge assistant**
- Loads `.txt`, `.pdf` and `.docx` documents
- Sentence-based chunking with configurable size and overlap
- Embeddings with `sentence-transformers/all-MiniLM-L6-v2`
- Vector storage in ChromaDB, with clinic metadata on every chunk
- Vector search, BM25 keyword search and hybrid retrieval
- Answers generated through Groq, limited to what the retrieved documents say
- Every answer returns its source chunks and their distance scores
- Retrieval evaluation tests

## Tech stack

Python 3.12, FastAPI, SQLAlchemy, Alembic, SQLite, Pydantic Settings, PyJWT, pwdlib, ChromaDB, sentence-transformers, rank-bm25, Groq, pytest.

## Project layout

```
api/          FastAPI app (main.py) and auth helpers
core/         Settings and security (JWT, hashing)
database/     Engine, session and base model
models/       Domain models and SQLAlchemy table models
schemas/      Pydantic request and response schemas
services/     Business logic for patients, appointments, users, tokens
rag/          Document loading, chunking, embeddings, retrieval, generation
scripts/      Repeatable ingestion and maintenance commands
migrations/   Alembic migrations
templates/    Jinja2 pages
static/       CSS
documents/    Sample knowledge-base documents (fictional clinic)
tests/        pytest suite, including tests/rag for retrieval evaluation
```

## Getting started

1. Create a virtual environment and install the dependencies:

   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Copy the example settings and fill in your own values:

   ```bash
   cp .env.example .env
   ```

   | Variable | Purpose |
   | --- | --- |
   | `JWT_SECRET_KEY` | Secret used to sign JWTs. Generate one with `python -c "import secrets; print(secrets.token_urlsafe(32))"` |
   | `JWT_ALGORITHM` | Defaults to `HS256` |
   | `ACCESS_TOKEN_EXPIRE_MINUTES` | Defaults to `30` |
   | `GROQ_API_KEY` | API key for the Groq LLM |
   | `RAG_CLINIC_ID` | Clinic whose documents the assistant searches. Defaults to `101` |
   | `RAG_COLLECTION_NAME` | Chroma collection used by the RAG API. The example value is `greencare_categorized_v2` |

3. Create the database:

   ```bash
   python create_tables.py
   alembic upgrade head
   ```

4. Build the categorized knowledge collection in ChromaDB (stored in `./chroma_db`):

   ```bash
   python scripts/ingest_categorized_documents.py --reset
   ```

   The script reads the nine category-specific text files in `documents/`, assigns each its canonical category and a unique document ID, then checks the stored categories. `--reset` deletes and rebuilds only the collection named by `--collection` (default: `greencare_categorized_v2`). Omit `--reset` for a first build; the script stops if that collection already exists, preventing accidental duplicates.

   To use another clinic ID or collection name:

   ```bash
   python scripts/ingest_categorized_documents.py --reset --clinic-id 101 --collection greencare_categorized_v2
   ```

5. Run the app:

   ```bash
   uvicorn api.main:app --reload
   ```

   The interactive API docs are at http://127.0.0.1:8000/docs.

## Using the RAG assistant

Get a token from `POST /login/jwt`, then ask a question:

```bash
curl -X POST http://127.0.0.1:8000/api/rag/ask \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"question": "Do I need to fast before a blood test?"}'
```

The response holds an `answer` and a list of `sources`, each with its document id, chunk text and distance score. If the documents don't cover the question, the assistant says so instead of guessing.

## Running tests

```bash
pytest
```

## Sample data

The documents in `documents/` describe GreenCare Clinic, which is fictional. They exist only for testing retrieval and are not real medical guidance.
