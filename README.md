# AI Scaffolded Ideation

Local-first prototype for an AI scaffolded ideation system.

## Stack

- Frontend: React + Vite + TypeScript
- Backend: FastAPI + Python
- Storage: local JSON/files only, no database

## Repository Layout

```txt
.
├── frontend/           # React + Vite web app
├── backend/            # FastAPI backend and LLM orchestration
├── shared/             # API contract, prompt drafts, sample payloads
├── data/               # Local runtime data, ignored by git
└── scripts/            # Local development helpers
```

## Local Development

Install dependencies once:

```bash
cd frontend
npm install

cd ../backend
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Copy env files:

```bash
cp frontend/.env.example frontend/.env
cp backend/.env.example backend/.env
```

Run both apps:

```bash
./scripts/dev.sh
```

Or run them separately:

```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000

cd frontend
npm run dev
```

Frontend runs on `http://localhost:3000`.
Backend runs on `http://localhost:8000`.
