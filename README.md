# AI-Powered Notes App (Next.js + FastAPI + Gemini)

Features:
- Summarization (Gemini)
- Auto-tagging (Gemini)
- Semantic search (Gemini embeddings)

## Monorepo Layout
- `backend/` – FastAPI + SQLite. Stores notes and embeddings; calls Gemini.
- `frontend/` – Next.js 14 app router UI.

## Dev Setup

1) Backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# put your GOOGLE_API_KEY=... in .env
uvicorn app.main:app --reload --port 8000
```

2) Frontend
```bash
cd ../frontend
cp .env.local.example .env.local
npm install
npm run dev
```

Open http://localhost:3000 and start adding notes.

## Notes

- The backend normalizes embeddings, enabling cosine-similarity search with a single dot product.
- Tagging persists tags on the note; summarization is on-demand.
- For production, consider moving embeddings to a vector DB (e.g., pgvector, Pinecone) and adding pagination & auth.
