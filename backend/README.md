# AI Notes Backend (FastAPI + Gemini)

This FastAPI backend powers the AI Notes app with:
- Note storage in SQLite
- Summarization & Tagging via Gemini (`GEMINI_GENERATION_MODEL`)
- Semantic Search via embeddings (`GEMINI_EMBEDDING_MODEL`)

## Quickstart

```bash
cd backend
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # add your GOOGLE_API_KEY
uvicorn app.main:app --reload --port 8000
```

The API will listen at `http://localhost:8000`.

## Environment Variables

- `GOOGLE_API_KEY` – your Gemini API key
- `CORS_ORIGINS` – comma-separated list of allowed origins (for Next.js dev: `http://localhost:3000`)
- `GEMINI_GENERATION_MODEL` – default: `gemini-1.5-flash`
- `GEMINI_EMBEDDING_MODEL` – default: `text-embedding-004`

## Endpoints

- `POST /api/notes` – create a note `{title, content}`; stores embedding
- `GET /api/notes` – list notes
- `GET /api/notes/{note_id}` – fetch a single note
- `POST /api/notes/{note_id}/summarize` – get an abstractive summary
- `POST /api/notes/{note_id}/tag` – auto-tag note; returns array of tags and persists them
- `GET /api/search?q=...` – semantic search by query string; returns ranked notes

## Data Model

- `notes(id, title, content, tags_json, created_at)`
- `note_embeddings(note_id, vector_json)` – L2-normalized embedding vector stored as JSON array of floats
