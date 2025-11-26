import { FormEvent, useState } from 'react'
import api from '../api/client'
import { NavBar } from '../components/NavBar'

interface SourceItem {
  doc_id: string
  filename: string
  snippet: string
}

interface QAResponse {
  answer: string
  sources: SourceItem[]
  chat_id: string
  message_id: string
}

export function ChatPage() {
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [sources, setSources] = useState<SourceItem[]>([])

  const ask = async (e: FormEvent) => {
    e.preventDefault()
    const res = await api.post<QAResponse>('/assistant/ask', { question })
    setAnswer(res.data.answer)
    setSources(res.data.sources)
  }

  return (
    <>
      <NavBar />
      <div className="container">
        <h2>Chat with SOPs</h2>
        <div className="card">
          <form onSubmit={ask}>
            <textarea
              className="input"
              placeholder="Ask about damaged pallets, inbound checks, returns, safety..."
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              rows={3}
            />
            <button className="button" type="submit">Ask Assistant</button>
          </form>
        </div>
        {answer && (
          <div className="card">
            <h3>Answer</h3>
            <p>{answer}</p>
            <h4>Sources</h4>
            {sources.map((src) => (
              <div key={src.doc_id} style={{ marginBottom: 8 }}>
                <strong>{src.filename}</strong>
                <p style={{ margin: 0, color: '#4b5563' }}>{src.snippet}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    </>
  )
}
