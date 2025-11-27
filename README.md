# CopyMaster - Full Stack (FastAPI backend + templates frontend)

Features included:
- FastAPI backend with JWT authentication (register, login)
- SQLite default DB (Postgres via env/Docker Compose)
- AI adapter with MOCK mode and placeholder for OpenAI
- Frontend templates (Jinja2) with login/register/dashboard that call API
- Dockerfile + docker-compose.yml for production + Postgres
- Simple rate limiting placeholder and usage logging (basic)
- Instructions to run locally and with Docker

## Run locally (dev)
1. python -m venv .venv
2. source .venv/bin/activate  (Windows: .venv\\Scripts\\activate)
3. pip install -r requirements.txt
4. cp .env.example .env
5. uvicorn copymaster.main:app --reload --host 0.0.0.0 --port 8000
6. Open http://localhost:8000/

## Run with Docker Compose (Postgres)
1. docker-compose up --build
2. Open http://localhost:8000
