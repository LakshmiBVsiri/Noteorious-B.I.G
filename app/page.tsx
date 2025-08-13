'use client'
import { useEffect, useState } from 'react'
import axios from 'axios'
import { formatDistanceToNow } from 'date-fns'

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000'

type Note = {
  id: number
  title: string
  content: string
  tags: string[]
  created_at: string
}

type SearchHit = {
  id: number
  title: string
  snippet: string
  score: number
  tags: string[]
}

export default function Home() {
  const [notes, setNotes] = useState<Note[]>([])
  const [title, setTitle] = useState('')
  const [content, setContent] = useState('')
  const [loading, setLoading] = useState(false)
  const [query, setQuery] = useState('')
  const [results, setResults] = useState<SearchHit[] | null>(null)
  const [busyNoteId, setBusyNoteId] = useState<number | null>(null)

  async function refreshNotes() {
    const res = await axios.get(`${API_BASE}/api/notes`)
    setNotes(res.data)
  }

  useEffect(() => {
    refreshNotes().catch(console.error)
  }, [])

  async function addNote(e: React.FormEvent) {
    e.preventDefault()
    setLoading(true)
    try {
      await axios.post(`${API_BASE}/api/notes`, { title, content })
      setTitle(''); setContent('')
      await refreshNotes()
    } catch (e) {
      alert('Failed to add note. Check backend logs / .env.')
    } finally {
      setLoading(false)
    }
  }

  async function summarize(id: number) {
    setBusyNoteId(id)
    try {
      const res = await axios.post(`${API_BASE}/api/notes/${id}/summarize`)
      alert(res.data.summary)
    } catch (e) {
      alert('Summarization failed. Check API key / backend logs.')
    } finally {
      setBusyNoteId(null)
    }
  }

  async function autotag(id: number) {
    setBusyNoteId(id)
    try {
      await axios.post(`${API_BASE}/api/notes/${id}/tag`)
      await refreshNotes()
    } catch (e) {
      alert('Tagging failed.')
    } finally {
      setBusyNoteId(null)
    }
  }

  async function doSearch(e: React.FormEvent) {
    e.preventDefault()
    if (!query.trim()) return
    try {
      const res = await axios.get(`${API_BASE}/api/search`, { params: { q: query } })
      setResults(res.data)
    } catch (e) {
      alert('Search failed.')
    }
  }

  return (
    <main className="max-w-5xl mx-auto p-6 space-y-8">
      <header className="flex flex-col sm:flex-row sm:items-end gap-4 justify-between">
        <div>
          <h1 className="text-3xl font-bold">AI Notes (Gemini)</h1>
          <p className="text-slate-600">Summarize, tag, and semantic-search your notes.</p>
        </div>
        <form onSubmit={doSearch} className="flex gap-2">
          <input
            className="px-3 py-2 rounded-lg border w-72"
            placeholder="Semantic search..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <button className="px-4 py-2 rounded-lg bg-blue-600 text-white">Search</button>
        </form>
      </header>

      {results && (
        <section className="bg-white rounded-2xl shadow p-4">
          <div className="flex items-center justify-between mb-2">
            <h2 className="text-xl font-semibold">Results</h2>
            <button className="text-sm underline" onClick={() => setResults(null)}>Clear</button>
          </div>
          <ul className="space-y-3">
            {results.map((r) => (
              <li key={r.id} className="p-3 rounded-xl border">
                <div className="flex items-center justify-between">
                  <div className="font-medium">{r.title}</div>
                  <div className="text-xs text-slate-500">score {r.score.toFixed(3)}</div>
                </div>
                <p className="text-sm text-slate-700 mt-1">{r.snippet}</p>
                {r.tags?.length > 0 && (
                  <div className="mt-2 flex flex-wrap gap-2">
                    {r.tags.map((t, i) => (
                      <span key={i} className="text-xs px-2 py-1 rounded-full bg-slate-100 border">{t}</span>
                    ))}
                  </div>
                )}
              </li>
            ))}
          </ul>
        </section>
      )}

      <section className="bg-white rounded-2xl shadow p-4">
        <h2 className="text-xl font-semibold mb-3">Add Note</h2>
        <form onSubmit={addNote} className="space-y-3">
          <input
            className="w-full px-3 py-2 rounded-lg border"
            placeholder="Title"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            required
            maxLength={200}
          />
          <textarea
            className="w-full px-3 py-2 rounded-lg border h-40"
            placeholder="Paste your note content here..."
            value={content}
            onChange={(e) => setContent(e.target.value)}
            required
          />
          <button disabled={loading} className="px-4 py-2 rounded-lg bg-green-600 text-white">
            {loading ? 'Adding...' : 'Add Note'}
          </button>
        </form>
      </section>

      <section className="space-y-3">
        {notes.map((n) => (
          <article key={n.id} className="bg-white rounded-2xl shadow p-4">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-semibold">{n.title}</h3>
              <div className="text-xs text-slate-500">added {formatDistanceToNow(new Date(n.created_at), { addSuffix: true })}</div>
            </div>
            <p className="text-sm text-slate-800 mt-1 whitespace-pre-wrap">{n.content}</p>
            {n.tags?.length > 0 && (
              <div className="mt-2 flex flex-wrap gap-2">
                {n.tags.map((t, i) => (
                  <span key={i} className="text-xs px-2 py-1 rounded-full bg-slate-100 border">{t}</span>
                ))}
              </div>
            )}
            <div className="mt-3 flex gap-2">
              <button
                className="px-3 py-1.5 rounded-lg border"
                onClick={() => summarize(n.id)}
                disabled={busyNoteId === n.id}
              >
                {busyNoteId === n.id ? 'Working…' : 'Summarize'}
              </button>
              <button
                className="px-3 py-1.5 rounded-lg border"
                onClick={() => autotag(n.id)}
                disabled={busyNoteId === n.id}
              >
                {busyNoteId === n.id ? 'Working…' : 'Auto‑tag'}
              </button>
            </div>
          </article>
        ))}
        {notes.length === 0 && (
          <div className="text-center text-slate-500">No notes yet. Add your first note above.</div>
        )}
      </section>
    </main>
  )
}
