import json
import sqlite3
from datetime import datetime
from contextlib import contextmanager
import numpy as np
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "notes.db")

def init_db():
    with sqlite3.connect(DB_PATH) as con:
        cur = con.cursor()
        cur.execute(
            '''
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                tags_json TEXT DEFAULT '[]',
                created_at TEXT NOT NULL
            )
            '''
        )
        cur.execute(
            '''
            CREATE TABLE IF NOT EXISTS note_embeddings (
                note_id INTEGER UNIQUE,
                vector_json TEXT NOT NULL,
                FOREIGN KEY(note_id) REFERENCES notes(id) ON DELETE CASCADE
            )
            '''
        )
        con.commit()

@contextmanager
def get_con():
    con = sqlite3.connect(DB_PATH)
    try:
        yield con
    finally:
        con.close()

def add_note(title: str, content: str) -> int:
    created_at = datetime.utcnow().isoformat()
    with get_con() as con:
        cur = con.cursor()
        cur.execute(
            "INSERT INTO notes (title, content, created_at) VALUES (?, ?, ?)",
            (title, content, created_at),
        )
        note_id = cur.lastrowid
        con.commit()
        return note_id

def update_tags(note_id: int, tags: list):
    with get_con() as con:
        cur = con.cursor()
        cur.execute(
            "UPDATE notes SET tags_json=? WHERE id=?",
            (json.dumps(tags), note_id),
        )
        con.commit()

def get_note(note_id: int):
    with get_con() as con:
        cur = con.cursor()
        cur.execute("SELECT id, title, content, tags_json, created_at FROM notes WHERE id=?", (note_id,))
        row = cur.fetchone()
        if not row:
            return None
        return {
            "id": row[0],
            "title": row[1],
            "content": row[2],
            "tags": json.loads(row[3] or "[]"),
            "created_at": row[4],
        }

def list_notes():
    with get_con() as con:
        cur = con.cursor()
        cur.execute("SELECT id, title, content, tags_json, created_at FROM notes ORDER BY id DESC")
        rows = cur.fetchall()
        return [
            {
                "id": r[0],
                "title": r[1],
                "content": r[2],
                "tags": json.loads(r[3] or "[]"),
                "created_at": r[4],
            }
            for r in rows
        ]

def upsert_embedding(note_id: int, vector: list[float]):
    # normalize before storing
    v = np.array(vector, dtype=float)
    norm = np.linalg.norm(v) + 1e-10
    v = (v / norm).tolist()
    with get_con() as con:
        cur = con.cursor()
        cur.execute(
            "INSERT INTO note_embeddings (note_id, vector_json) VALUES (?, ?) "
            "ON CONFLICT(note_id) DO UPDATE SET vector_json=excluded.vector_json",
            (note_id, json.dumps(v)),
        )
        con.commit()

def get_all_embeddings():
    with get_con() as con:
        cur = con.cursor()
        cur.execute(
            "SELECT n.id, n.title, n.content, n.tags_json, n.created_at, e.vector_json "
            "FROM notes n JOIN note_embeddings e ON n.id = e.note_id"
        )
        rows = cur.fetchall()
        results = []
        for r in rows:
            results.append({
                "id": r[0],
                "title": r[1],
                "content": r[2],
                "tags": json.loads(r[3] or "[]"),
                "created_at": r[4],
                "vector": json.loads(r[5]),
            })
        return results
