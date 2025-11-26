import { FormEvent, useEffect, useState } from 'react'
import api from '../api/client'
import { NavBar } from '../components/NavBar'

interface DocumentItem {
  id: string
  file_name: string
  status: string
  knowledge_base_id: string
  created_at: string
}

export function DocumentPage() {
  const [documents, setDocuments] = useState<DocumentItem[]>([])
  const [files, setFiles] = useState<FileList | null>(null)
  const [kbId, setKbId] = useState('')
  const [message, setMessage] = useState('')

  const loadDocuments = async () => {
    const res = await api.get('/document/')
    setDocuments(res.data.items || [])
  }

  useEffect(() => {
    loadDocuments()
  }, [])

  const handleUpload = async (e: FormEvent) => {
    e.preventDefault()
    if (!files || !kbId) {
      setMessage('Please select a KB ID and files to upload')
      return
    }
    const form = new FormData()
    Array.from(files).forEach((file) => form.append('files', file))
    form.append('kb_id', kbId)
    await api.post('/document/', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    setMessage('Upload started')
    setFiles(null)
    await loadDocuments()
  }

  const handleDelete = async (id: string) => {
    await api.delete(`/document/${id}`)
    await loadDocuments()
  }

  return (
    <>
      <NavBar />
      <div className="container">
        <h2>SOP Library</h2>
        <div className="card">
          <form onSubmit={handleUpload}>
            <input
              className="input"
              placeholder="Warehouse SOP Library ID"
              value={kbId}
              onChange={(e) => setKbId(e.target.value)}
            />
            <input
              className="input"
              type="file"
              multiple
              onChange={(e) => setFiles(e.target.files)}
            />
            <button className="button" type="submit">Upload SOPs</button>
          </form>
          {message && <p>{message}</p>}
        </div>
        <div className="card">
          <h3>Uploaded SOPs</h3>
          {documents.map((doc) => (
            <div key={doc.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
              <div>
                <strong>{doc.file_name}</strong>
                <div className="tag">{doc.status}</div>
              </div>
              <button className="button secondary" onClick={() => handleDelete(doc.id)}>
                Delete
              </button>
            </div>
          ))}
        </div>
      </div>
    </>
  )
}
