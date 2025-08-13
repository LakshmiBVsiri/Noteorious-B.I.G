from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import numpy as np
import google.generativeai as genai

from . import db
from .schemas import NoteIn, NoteOut, SummarizeOut, TagOut, SearchHit

# -----------------------------
# Hardcoded configuration
# -----------------------------
GOOGLE_API_KEY = "AIzaSyBmKEXypXqywE1Z8HRnCxkycxfyX3bsbg4"
CORS_ORIGINS = ["http://localhost:3000", "https://localhost:3000"]
GENERATION_MODEL_NAME = "gemini-1.5-pro"
EMBEDDING_MODEL_NAME = "text-embedding-004"

# Configure Gemini
genai.configure(api_key=GOOGLE_API_KEY)

# Create model instances once
generation_model = genai.GenerativeModel(model_name=GENERATION_MODEL_NAME)

def embed_text(text: str):
    """Embed text using Gemini embeddings API."""
    result = genai.embed_content(model=EMBEDDING_MODEL_NAME, content=text)
    return result["embedding"]

# -----------------------------
# FastAPI app
# -----------------------------
app = FastAPI(title="AI Notes Backend (Gemini)")

# -----------------------------
# CORS
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Startup
# -----------------------------
@app.on_event("startup")
def on_startup():
    db.init_db()

# -----------------------------
# Routes
# -----------------------------
@app.get("/api/health")
def health():
    return {"ok": True}


@app.post("/api/notes", response_model=NoteOut)
def create_note(note: NoteIn):
    note_id = db.add_note(note.title, note.content)
    try:
        vec = embed_text(f"{note.title}\n\n{note.content}")
        db.upsert_embedding(note_id, vec)
    except Exception as e:
        print("Embedding error:", e)
    return db.get_note(note_id)


@app.get("/api/notes", response_model=List[NoteOut])
def list_notes():
    return db.list_notes()


@app.get("/api/notes/{note_id}", response_model=NoteOut)
def get_note(note_id: int):
    n = db.get_note(note_id)
    if not n:
        raise HTTPException(status_code=404, detail="Note not found")
    return n


@app.post("/api/notes/{note_id}/summarize", response_model=SummarizeOut)
def summarize(note_id: int):
    n = db.get_note(note_id)
    if not n:
        raise HTTPException(status_code=404, detail="Note not found")

    prompt = (
        "You are an expert note summarizer. Produce a tight, faithful summary "
        "in 3-5 sentences. Focus on key facts, structure, and action items if present.\n\n"
        f"Title: {n['title']}\n"
        f"Content:\n{n['content']}"
    )

    try:
        resp = generation_model.generate_content(prompt)
        summary = (resp.text or "").strip()
        return {"summary": summary}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summarization failed: {e}")


@app.post("/api/notes/{note_id}/tag", response_model=TagOut)
def tag(note_id: int):
    n = db.get_note(note_id)
    if not n:
        raise HTTPException(status_code=404, detail="Note not found")

    prompt = (
        "Extract 3-7 concise, single- or two-word topical tags for the note. "
        "Return ONLY a comma-separated list of tags, no explanations.\n\n"
        f"Title: {n['title']}\n"
        f"Content:\n{n['content']}"
    )

    try:
        resp = generation_model.generate_content(prompt)
        tags_str = (resp.text or "").strip()
        tags = [t.strip() for t in tags_str.split(",") if t.strip()]
        db.update_tags(note_id, tags)
        return {"tags": tags}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tagging failed: {e}")


@app.get("/api/search", response_model=List[SearchHit])
def search(q: str = Query(..., min_length=1, description="Search query")):
    try:
        q_vec = np.array(embed_text(q), dtype=float)
        q_vec = q_vec / (np.linalg.norm(q_vec) + 1e-10)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Embedding failed: {e}")

    rows = db.get_all_embeddings()
    hits = []
    for r in rows:
        v = np.array(r["vector"], dtype=float)
        score = float(np.dot(q_vec, v))
        snippet = (r["content"][:200] + ("..." if len(r["content"]) > 200 else ""))
        hits.append({
            "id": r["id"],
            "title": r["title"],
            "snippet": snippet,
            "score": score,
            "tags": r["tags"],
        })

    hits.sort(key=lambda x: x["score"], reverse=True)
    return hits[:20]
