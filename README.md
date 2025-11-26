# Warehouse Knowledge Assistant

Self-hosted Retrieval-Augmented Generation (RAG) platform for warehouse teams. Upload SOPs, safety manuals, checklists, and process docs, then let staff chat with an AI assistant that cites the right procedures.

<p align="center">
  <img src="assets/images/rag-drawio.png" alt="Warehouse Knowledge Assistant Diagram" width="650" height="auto">
</p>

## Stack
- **Backend**: FastAPI with JWT auth, API versioning, and Swagger
- **Data**: PostgreSQL + pgvector for vector search
- **Storage**: MinIO for SOP files
- **Queue/Cache**: Redis + Celery
- **LLM**: Ollama (local models)
- **Frontend**: React + TypeScript (Vite) in `/frontend`
- **Proxy**: Nginx

## Core Concepts
- **Warehouse SOP Library**: formerly "knowledge base". Organize SOPs, manuals, and safety procedures.
- **Documents**: SOPs, checklists, manuals, incident playbooks, and return/damage workflows.
- **Users & Roles**:
  - `admin`: manage users, SOP libraries, documents, and settings.
  - `staff`: upload/view SOPs and chat with the assistant.
  - (future) `supervisor`: analytics/read-only insights.

## Running with Docker Compose
1. Copy env and set secrets:
   ```bash
   cp .env.example .env
   ```
2. Configure required values in `.env` (database, MinIO keys, JWT secrets). Set `LLM_MODEL` and `OLLAMA_HOST` for your local Ollama server.
3. Build and start the stack (backend, frontend, Ollama, Redis, Postgres, MinIO, Nginx):
   ```bash
   docker-compose up --build
   ```
4. Access services:
   - Frontend: http://localhost:3000
   - Backend (through Nginx): http://localhost
   - Swagger: http://localhost/docs
   - MinIO console: http://localhost:9001

## Configuring Ollama
- Default model: set `LLM_MODEL` in `.env` (e.g., `LLM_MODEL=deepseek-r1:8b`).
- Endpoint: `OLLAMA_HOST=http://ollama:11434` (internal) and mapped to host `11435`.
- Compose pulls the model on startup. If you change models, restart with `docker-compose up --build`.

## Creating the first admin user
Use the signup endpoint then patch the role in the database (or add an admin seeder as needed):
```bash
# Signup
curl -X POST http://localhost/v1/oauth/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","username":"admin","first_name":"Admin","last_name":"User","password":"ChangeMe123!","confirm_password":"ChangeMe123!"}'

# Update role to admin (psql)
psql "$POSTGRES_URL" -c "UPDATE \"user\" SET role='admin' WHERE email='admin@example.com';"
```

## Uploading SOPs and chatting
1. Create a Warehouse SOP Library via the `/v1/kb` endpoints.
2. Upload SOP documents to that library with `/v1/document` (the React UI exposes upload and delete under "SOP Library").
3. Ask questions on the Chat page. The assistant responds with answers and source snippets:
   ```json
   {
     "question": "How do we handle a damaged pallet on inbound?",
     "answer": "...",
     "sources": [{"doc_id": "...", "filename": "damage-procedure.pdf", "snippet": "..."}]
   }
   ```
4. Each Q/A stores the user ID, timestamp, and referenced documents for traceability.

## Local development (without Docker)
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Tests
```bash
pytest -q
```
