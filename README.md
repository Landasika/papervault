# PaperVault

> Local-first paper management system for researchers and AI agents.

PaperVault manages PDFs + metadata with a production-style API and web UI.
It supports both **human workflows** (web board) and **agent workflows** (CLI/API automation).

---

## Highlights

- PDF upload (single / batch)
- Import from URL
- Search with filters (query / tag / read status / pagination)
- Paper detail (including abstract), update, delete, download
- Tag & collection management
- Activity timeline & system stats
- Token-based API auth
- Docker Compose deployment
- Smoke test script + pytest base

---

## Architecture

- **Frontend**: React + Vite + TypeScript (`/frontend`)
- **Backend**: FastAPI + SQLAlchemy (`/backend`)
- **DB**: PostgreSQL 15
- **Migrations**: Alembic
- **Storage**: local files in `/storage/papers`

---

## Project Structure

```text
/root/papervault
├── backend/                 # FastAPI service
├── frontend/                # Main React app (5173)
├── storage/papers/          # PDF files
├── scripts/smoke.sh         # End-to-end smoke check
├── tools/
│   ├── board-ui/            # Lightweight board UI + proxy (18900)
│   │   ├── index.html
│   │   └── server.py
│   └── skills/              # Packaged skills and skill sources
│       ├── papervault-board-ops.skill
│       └── papervault-board-ops-skill/
├── docs/screenshots/        # Project screenshots
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Quick Start (Docker)

```bash
cd /root/papervault
cp .env.example .env
docker compose up -d --build
```

### Access

- Frontend (React): `http://127.0.0.1:5173`
- Backend API: `http://127.0.0.1:8000`
- API docs (Swagger): `http://127.0.0.1:8000/docs`

---

## Board UI (same-origin proxy, no CORS)

A lightweight board is provided at `tools/board-ui`.

### Start

```bash
cd /root/papervault/tools/board-ui
python3 server.py
```

### Access

- Local: `http://127.0.0.1:18900/`
- LAN: `http://<your-ip>:18900/`

This server proxies `/api/*` to `127.0.0.1:8000`, so browser requests stay same-origin and avoid CORS issues.

---

## Environment

Key `.env` fields:

```env
POSTGRES_DB=papervault
POSTGRES_USER=papervault
POSTGRES_PASSWORD=papervault
DATABASE_URL=postgresql+psycopg://papervault:papervault@db:5432/papervault
APP_ENV=dev
API_TOKEN=dev-token
```

Most business APIs require:

```http
X-API-Token: <API_TOKEN>
```

---

## API Overview

### Health / Stats
- `GET /api/v1/health`
- `GET /api/v1/stats`

### Papers
- `GET /api/v1/papers`
- `POST /api/v1/papers/upload`
- `POST /api/v1/papers/upload/batch`
- `POST /api/v1/papers/fetch`
- `GET /api/v1/papers/{id}`
- `PUT /api/v1/papers/{id}`
- `DELETE /api/v1/papers/{id}`
- `GET /api/v1/papers/{id}/download`

### Tags / Collections / Activities
- `GET|POST|PUT|DELETE /api/v1/tags...`
- `GET|POST|PUT|DELETE /api/v1/collections...`
- `GET /api/v1/activities`

---

## Validation & Diagnostics

### 1) Smoke

```bash
cd /root/papervault
./scripts/smoke.sh
```

Expected: final line `Smoke OK`.

### 2) Frontend build check

```bash
cd /root/papervault/frontend
npm install
npm run build
```

### 3) Docker runtime status

```bash
docker compose ps
docker compose logs -f backend
docker compose logs -f frontend
```

---

## Known Issues Found & Fixed During Cleanup

1. **CORS errors when using board UI against :8000 directly**
   - Symptom: browser `NetworkError`, OPTIONS 405, missing `Access-Control-Allow-Origin`
   - Fix: use `tools/board-ui/server.py` same-origin proxy (`:18900/api/* -> :8000/api/*`)

2. **Duplicate/temporary artifacts at repo root**
   - Moved generated screenshots to `docs/screenshots/`
   - Moved board/skill artifacts under `tools/` to keep root clean

3. **Frontend build dependency mismatch in host shell**
   - Symptom: `vite: command not found`
   - Fix: run `npm install` before `npm run build` (or use containerized workflow)

---

## Skill for Agent Workflows

For upload/download/search operations with board collaboration:

- Package: `/root/papervault/tools/skills/papervault-board-ops.skill`
- Source: `/root/papervault/tools/skills/papervault-board-ops-skill/`

Install example:

```bash
openclaw skill install /root/papervault/tools/skills/papervault-board-ops.skill
```

---

## Roadmap

- Introduce stricter metadata schema (research direction/year normalization)
- Add editable abstract/category in board UI
- Add CI pipeline (lint + test + build)
- Add production deployment profile (Nginx + static build + API gateway)

---

## License

Internal project / team-managed.
# papervault
