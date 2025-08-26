import React, { useEffect, useState } from 'react'

const API_BASE = (import.meta as any).env.VITE_API_BASE || 'http://localhost:8000'

type FileInfo = { path: string; name: string; size: number }

type ChatResult = {
  answer: string
  raw_answer: string
  critique: { verdict: string; issues: string[]; corrected_answer?: string }
  sources: { index: number; source: string }[]
}

function App() {
  const [files, setFiles] = useState<FileInfo[]>([])
  const [query, setQuery] = useState('')
  const [resp, setResp] = useState<ChatResult | null>(null)
  const [loading, setLoading] = useState(false)

  const refreshFiles = async () => {
    const r = await fetch(`${API_BASE}/files`)
    const j = await r.json()
    setFiles(j.files)
  }

  useEffect(() => { refreshFiles() }, [])

  const onUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0]
    if (!f) return
    const fd = new FormData()
    fd.append('file', f)
    await fetch(`${API_BASE}/upload`, { method: 'POST', body: fd })
    await refreshFiles()
  }

  const ask = async () => {
    if (!query.trim()) return
    setLoading(true)
    setResp(null)
    const r = await fetch(`${API_BASE}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, k: 5 })
    })
    const j = await r.json()
    setResp(j)
    setLoading(false)
  }

  return (
    <div style={{ maxWidth: 900, margin: '0 auto', padding: 24, fontFamily: 'Inter, system-ui, Arial' }}>
      <h1>Second Brain</h1>
      <p>Upload documents and chat with your knowledge base.</p>

      <section style={{ marginBottom: 24 }}>
        <h3>Upload</h3>
        <input type="file" onChange={onUpload} />
        <button onClick={refreshFiles} style={{ marginLeft: 8 }}>Refresh</button>
        <div style={{ marginTop: 8 }}>
          <strong>Files:</strong>
          <ul>
            {files.map(f => (
              <li key={f.path}>{f.name} <small>({Math.round(f.size/1024)} KB)</small></li>
            ))}
          </ul>
        </div>
      </section>

      <section>
        <h3>Chat</h3>
        <div style={{ display: 'flex', gap: 8 }}>
          <input style={{ flex: 1, padding: 8 }} value={query} onChange={e => setQuery(e.target.value)} placeholder="Ask a question about your documents..." />
          <button onClick={ask} disabled={loading}>{loading ? 'Thinking...' : 'Ask'}</button>
        </div>
        {resp && (
          <div style={{ marginTop: 16 }}>
            <h4>Answer</h4>
            <div style={{ whiteSpace: 'pre-wrap' }}>{resp.answer}</div>
            <details style={{ marginTop: 8 }}>
              <summary>Critic</summary>
              <div>Verdict: <strong>{resp.critique.verdict}</strong></div>
              {resp.critique.issues?.length ? (
                <ul>
                  {resp.critique.issues.map((i, idx) => <li key={idx}>{i}</li>)}
                </ul>
              ) : <div>No issues</div>}
            </details>
            <details style={{ marginTop: 8 }}>
              <summary>Sources</summary>
              <ul>
                {resp.sources.map(s => <li key={s.index}>Snippet {s.index} — {s.source}</li>)}
              </ul>
            </details>
          </div>
        )}
      </section>
    </div>
  )
}

export default App 