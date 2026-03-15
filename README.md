# AI Automated Social Media Video Pipeline

A production-grade system that continuously scrapes trending web content, generates short-form social media videos (AI-scripted, AI-voiced, subtitled, faceless), validates them with an LLM, and publishes them to Instagram Reels and YouTube Shorts.

---

## Table of Contents

1. [Architecture](#architecture)
2. [Repository Layout](#repository-layout)
3. [Prerequisites](#prerequisites)
4. [External Services](#external-services)
5. [Environment Variables](#environment-variables)
6. [Running with Docker Compose (Recommended)](#running-with-docker-compose-recommended)
7. [Running Locally Without Docker](#running-locally-without-docker)
8. [Port Reference](#port-reference)
9. [API Reference](#api-reference)
10. [Pipeline Flow](#pipeline-flow)
11. [Production Deployment](#production-deployment)
12. [Troubleshooting](#troubleshooting)

---

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│  FRONTEND  React 18 + TypeScript + Tailwind · Vite           │
│  Port 5173 (dev)  /  Port 80 (nginx production)              │
└────────────────────────────┬─────────────────────────────────┘
                             │ REST API (JSON)
                             ▼
┌──────────────────────────────────────────────────────────────┐
│  BACKEND  FastAPI 0.110 + SQLAlchemy 2 + Alembic             │
│  Port 8000                                                   │
│  ┌──────────┐ ┌──────────┐ ┌──────────────┐ ┌───────────┐   │
│  │Pipelines │ │  Logs    │ │  Analytics   │ │  Health   │   │
│  │  CRUD    │ │  Query   │ │  Aggregation │ │  Check    │   │
│  └──────────┘ └──────────┘ └──────────────┘ └───────────┘   │
│              Celery Beat Scheduler                           │
└────────────────────────────┬─────────────────────────────────┘
                             │ Celery tasks via Redis broker
                             ▼
┌──────────────────────────────────────────────────────────────┐
│  REDIS 7  (Broker + Result Backend)  Port 6379               │
└────────────────────────────┬─────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────┐
│  AI LAYER  Python 3.11 · LangChain · Celery Workers          │
│                                                              │
│  Scrape→Extract→Embed→Script(RAG)→Video→Audio→Sync           │
│                        →Render→Validate→Publish              │
└──────┬─────────────────────┬───────────────┬─────────────────┘
       │                     │               │
       ▼                     ▼               ▼
 PostgreSQL 16           ChromaDB        MinIO / S3
 Port 5432               Port 8001       Ports 9000/9001
 (configs,runs,logs)     (embeddings)    (video files)
```

### Services at a Glance

| Container | Image / Source | Role | Port |
|---|---|---|---|
| `frontend` | `./frontend` | React dashboard (Vite dev server) | 5173 |
| `backend` | `./backend` | FastAPI REST API (uvicorn) | 8000 |
| `celery-worker` | `./backend` | Background pipeline task worker | — |
| `celery-beat` | `./backend` | Periodic pipeline scheduler | — |
| `ai-worker` | `./ai-layer` | AI pipeline Celery worker (FFmpeg + Playwright) | — |
| `db` | `postgres:16` | Primary relational store | 5432 |
| `redis` | `redis:7-alpine` | Celery broker + result backend | 6379 |
| `chroma` | `chromadb/chroma:latest` | Vector embedding store | 8001 |
| `minio` | `minio/minio` | S3-compatible video asset store | 9000, 9001 |

---

## Repository Layout

```
ai-video-pipeline/
├── frontend/               # React 18 + TypeScript + Tailwind + Vite
│   ├── src/
│   │   ├── api/            # Typed Axios clients (pipelines, logs, analytics)
│   │   ├── components/     # common/, pipelines/, logs/, analytics/
│   │   ├── hooks/          # React Query data-fetching hooks
│   │   ├── pages/          # DashboardPage, PipelinesPage, LogsPage, AnalyticsPage
│   │   ├── types/          # TypeScript interfaces
│   │   └── utils/          # Formatters, constants
│   ├── package.json        # npm dependencies (react-hook-form, recharts, etc.)
│   ├── vite.config.ts      # Vite config (host 0.0.0.0, port 5173)
│   ├── tailwind.config.js
│   ├── Dockerfile          # Multi-stage: builder → production (nginx:80) | dev (5173)
│   └── nginx.conf
│
├── backend/                # FastAPI + Celery
│   ├── app/
│   │   ├── main.py         # FastAPI entry point (uvicorn)
│   │   ├── config.py       # pydantic-settings (reads .env)
│   │   ├── database.py     # SQLAlchemy engine + session
│   │   ├── models/         # pipeline.py, log.py, analytics.py
│   │   ├── schemas/        # Pydantic request/response models
│   │   ├── routers/        # pipelines, logs, analytics, health
│   │   ├── services/       # pipeline_service, scheduler_service, platform_service, storage_service
│   │   └── tasks/          # celery_app.py, pipeline_task.py, subtasks.py
│   ├── alembic/            # Database migrations
│   │   └── versions/0001_initial_schema.py
│   ├── alembic.ini         # Default URL: postgresql://user:pass@db:5432/videopipeline
│   ├── requirements.txt
│   └── Dockerfile          # python:3.11-slim → uvicorn app.main:app --port 8000
│
├── ai-layer/               # Python AI pipeline workers
│   ├── agents/             # One class per pipeline stage (base_agent + 10 agents)
│   ├── chains/             # LangChain RAG + validation chains
│   ├── prompts/            # Script, scene, subtitle, validation prompts
│   ├── tools/              # scraper, video_tools (FFmpeg), audio_tools, platform_tools
│   ├── vectorstore/        # chroma_store.py (default), pinecone_store.py (optional)
│   ├── utils/logger.py     # PipelineLogger — ships logs to backend /api/logs/internal
│   ├── config.py           # Reads all env vars via os.environ
│   ├── worker.py           # Celery worker entry point (celery -A worker worker)
│   ├── requirements.txt
│   └── Dockerfile          # python:3.11-slim + ffmpeg + chromium + playwright install
│
├── data-layer/             # Standalone data-service Docker Compose
│   ├── docker-compose.yml  # PostgreSQL 16, Redis 7, ChromaDB, MinIO (with healthchecks)
│   └── init-scripts/init.sql  # Enables uuid-ossp extension
│
├── docker-compose.yml      # Full-stack orchestration (all 9 services)
├── .env.example            # Root shared environment template
└── .progress.json          # Idempotency progress tracker
```

---

## Prerequisites

### Docker path (recommended)

| Requirement | Minimum version | Verify |
|---|---|---|
| Docker Desktop or Docker Engine | 24.0+ | `docker --version` |
| Docker Compose (v2 plugin) | 2.20+ | `docker compose version` |

### Local development path

| Requirement | Minimum version | Verify |
|---|---|---|
| Python | 3.11+ | `python3 --version` |
| Node.js | 20+ | `node --version` |
| npm | 9+ | `npm --version` |
| FFmpeg | 6.0+ | `ffmpeg -version` |

**macOS:**
```bash
brew install ffmpeg python@3.11 node
```

**Ubuntu / Debian:**
```bash
sudo apt-get update
sudo apt-get install -y ffmpeg python3.11 python3.11-venv nodejs npm
```

---

## External Services

### Required for the AI pipeline to run

| Service | Purpose | Where to get a key |
|---|---|---|
| **OpenAI API** | GPT-4o for script generation + validation; `text-embedding-3-small` for RAG | [platform.openai.com/api-keys](https://platform.openai.com/api-keys) |

### Optional — needed only for specific features

| Service | Feature gated | Where to get credentials |
|---|---|---|
| **ElevenLabs** | TTS voice audio (one of three supported providers) | [elevenlabs.io](https://elevenlabs.io) |
| **Anthropic API** | Alternative LLM (only if you change `LLM_MODEL`) | [console.anthropic.com](https://console.anthropic.com) |
| **Instagram Graph API** | Publishing to Instagram Reels | [developers.facebook.com](https://developers.facebook.com) |
| **YouTube Data API v3** | Publishing to YouTube Shorts | [console.cloud.google.com](https://console.cloud.google.com) |

> The dashboard, pipeline configuration, logs, and analytics all work without social-platform credentials. Publishing steps fail gracefully with logged errors and do not crash the pipeline.

---

## Environment Variables

All nine Docker Compose services read from a single root `.env` file.

### Create the root `.env`

```bash
cp .env.example .env
```

Edit `.env` with your values — annotated reference below:

```bash
# ─── Infrastructure (Docker Compose hostnames) ────────────────────────────────
DATABASE_URL=postgresql://user:pass@db:5432/videopipeline
REDIS_URL=redis://redis:6379/0
S3_ENDPOINT=http://minio:9000
S3_ACCESS_KEY=minioadmin
S3_SECRET_KEY=minioadmin
S3_BUCKET=videos

# ─── AI — REQUIRED ────────────────────────────────────────────────────────────
OPENAI_API_KEY=sk-...              # Required: LLM inference + embeddings

# ─── AI — Optional ────────────────────────────────────────────────────────────
ANTHROPIC_API_KEY=sk-ant-...       # Optional: alternative LLM provider
ELEVENLABS_API_KEY=...             # Optional: ElevenLabs TTS
CHROMA_PERSIST_DIR=./chroma_data   # ChromaDB persistence path (inside container)
LLM_MODEL=gpt-4o                   # Optional: override default LLM
EMBEDDING_MODEL=text-embedding-3-small  # Optional: override embedding model

# ─── Social Publishing — Optional ─────────────────────────────────────────────
INSTAGRAM_ACCESS_TOKEN=...
YOUTUBE_CLIENT_ID=...
YOUTUBE_CLIENT_SECRET=...
YOUTUBE_REFRESH_TOKEN=...

# ─── Backend ──────────────────────────────────────────────────────────────────
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/1
CORS_ORIGINS=http://localhost:5173

# ─── Frontend (used by Vite at build time) ────────────────────────────────────
VITE_API_BASE_URL=http://localhost:8000/api
```

### Complete variable reference

| Variable | Used by | Default | Required |
|---|---|---|---|
| `DATABASE_URL` | backend, ai-layer | `postgresql://user:pass@db:5432/videopipeline` | ✅ |
| `REDIS_URL` | backend, ai-layer | `redis://redis:6379/0` | ✅ |
| `CELERY_BROKER_URL` | backend | `redis://redis:6379/0` | ✅ |
| `CELERY_RESULT_BACKEND` | backend | `redis://redis:6379/1` | ✅ |
| `S3_ENDPOINT` | backend, ai-layer | `http://minio:9000` | ✅ |
| `S3_ACCESS_KEY` | backend, ai-layer | `minioadmin` | ✅ |
| `S3_SECRET_KEY` | backend, ai-layer | `minioadmin` | ✅ |
| `S3_BUCKET` | backend, ai-layer | `videos` | ✅ |
| `OPENAI_API_KEY` | ai-layer | — | ✅ |
| `CHROMA_PERSIST_DIR` | ai-layer | `./chroma_data` | ✅ |
| `CORS_ORIGINS` | backend | `http://localhost:5173` | ✅ |
| `VITE_API_BASE_URL` | frontend | `http://localhost:8000/api` | ✅ |
| `ANTHROPIC_API_KEY` | ai-layer | — | ❌ |
| `ELEVENLABS_API_KEY` | ai-layer | — | ❌ |
| `LLM_MODEL` | ai-layer | `gpt-4o` | ❌ |
| `EMBEDDING_MODEL` | ai-layer | `text-embedding-3-small` | ❌ |
| `BACKEND_URL` | ai-layer | `http://backend:8000` | ❌ |
| `INSTAGRAM_ACCESS_TOKEN` | ai-layer | — | ❌ |
| `YOUTUBE_CLIENT_ID` | ai-layer | — | ❌ |
| `YOUTUBE_CLIENT_SECRET` | ai-layer | — | ❌ |
| `YOUTUBE_REFRESH_TOKEN` | ai-layer | — | ❌ |

---

## Running with Docker Compose (Recommended)

### ⚠️ Known issue — fix before starting

The `celery-beat` service in `docker-compose.yml` references a scheduler that is **not** installed in `backend/requirements.txt`:

```yaml
# Current (broken):
command: celery -A app.tasks.celery_app beat --loglevel=info --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

Edit `docker-compose.yml` and change it to:

```yaml
# Fixed:
command: celery -A app.tasks.celery_app beat --loglevel=info
```

This uses the default in-memory scheduler, which matches the `celery_app.py` configuration (`beat_schedule={}` populated dynamically by `scheduler_service.py`).

---

### Step 1 — Configure environment

```bash
cp .env.example .env
# Edit .env — set OPENAI_API_KEY at minimum
```

### Step 2 — Build and start all services

```bash
docker compose up --build
```

> First build pulls base images and installs packages including Playwright Chromium — expect **5–10 minutes** on the initial run.

To run detached:
```bash
docker compose up --build -d
```

### Step 3 — Apply database migrations

Once the `db` and `backend` containers are healthy (wait ~15 seconds after start):

```bash
docker compose exec backend alembic upgrade head
```

This applies `alembic/versions/0001_initial_schema.py` which creates the `pipelines`, `pipeline_runs`, `pipeline_logs`, and `analytics_cache` tables.

> **Note:** `app/main.py` also calls `Base.metadata.create_all()` on startup. If tables already exist, `alembic upgrade head` will stamp the migration as applied without re-creating them.

### Step 4 — Verify services

```bash
docker compose ps
```

All containers should show `running`. Spot-check with:

```bash
curl http://localhost:8000/api/health
# Expected: {"status":"healthy","checks":{"postgres":"ok","redis":"ok"}}
```

### Step 5 — Open the dashboard

| URL | Purpose |
|---|---|
| http://localhost:5173 | React dashboard |
| http://localhost:8000/docs | FastAPI Swagger UI (interactive API docs) |
| http://localhost:8000/api/health | Health check |
| http://localhost:9001 | MinIO console (login: `minioadmin` / `minioadmin`) |
| http://localhost:8001 | ChromaDB HTTP API |

### Step 6 — Create your first pipeline

1. Open **http://localhost:5173/pipelines**
2. Click **Create Pipeline**
3. Enter a scraping URL (e.g. `https://techcrunch.com/`)
4. Choose frequency, platforms, video tool, audio tool, language
5. Click **Create Pipeline**
6. Click **Run** to trigger an immediate execution and watch logs at **/logs**

---

## Running Locally Without Docker

Run each component in its own terminal. Use the data-layer Compose file to start the required infrastructure services.

### Service start order

```
1. PostgreSQL  ─┐
2. Redis        ├─ data-layer/docker-compose.yml
3. ChromaDB     │
4. MinIO       ─┘
5. Backend API         (uvicorn, after alembic upgrade head)
6. Celery Worker       (backend venv)
7. Celery Beat         (backend venv)
8. AI Layer Worker     (ai-layer venv)
9. Frontend Dev Server (npm run dev)
```

---

### Step 0 — Start infrastructure services

```bash
cd data-layer
docker compose up -d
cd ..
```

Wait for health checks to pass (about 10 seconds):
```bash
docker compose -f data-layer/docker-compose.yml ps
```

---

### Terminal 1 — Backend API

```bash
cd backend

python3.11 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Local dev uses localhost instead of Docker service hostnames
export DATABASE_URL="postgresql://user:pass@localhost:5432/videopipeline"
export REDIS_URL="redis://localhost:6379/0"
export CELERY_BROKER_URL="redis://localhost:6379/0"
export CELERY_RESULT_BACKEND="redis://localhost:6379/1"
export S3_ENDPOINT="http://localhost:9000"
export S3_ACCESS_KEY="minioadmin"
export S3_SECRET_KEY="minioadmin"
export S3_BUCKET="videos"
export CORS_ORIGINS="http://localhost:5173"
export OPENAI_API_KEY="sk-..."

# Run migrations first
alembic upgrade head

# Start API
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

### Terminal 2 — Celery Worker (backend)

```bash
cd backend
source venv/bin/activate

export DATABASE_URL="postgresql://user:pass@localhost:5432/videopipeline"
export REDIS_URL="redis://localhost:6379/0"
export CELERY_BROKER_URL="redis://localhost:6379/0"
export CELERY_RESULT_BACKEND="redis://localhost:6379/1"
export OPENAI_API_KEY="sk-..."

celery -A app.tasks.celery_app worker --loglevel=info --concurrency=4
```

---

### Terminal 3 — Celery Beat Scheduler (backend)

```bash
cd backend
source venv/bin/activate

export CELERY_BROKER_URL="redis://localhost:6379/0"
export CELERY_RESULT_BACKEND="redis://localhost:6379/1"

# Do NOT add --scheduler django_celery_beat — package is not installed
celery -A app.tasks.celery_app beat --loglevel=info
```

---

### Terminal 4 — AI Layer Worker

```bash
cd ai-layer

python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Install Playwright Chromium browser binaries
playwright install chromium

# Verify FFmpeg
ffmpeg -version

export OPENAI_API_KEY="sk-..."
export REDIS_URL="redis://localhost:6379/0"
export DATABASE_URL="postgresql://user:pass@localhost:5432/videopipeline"
export S3_ENDPOINT="http://localhost:9000"
export S3_ACCESS_KEY="minioadmin"
export S3_SECRET_KEY="minioadmin"
export S3_BUCKET="videos"
export CHROMA_PERSIST_DIR="./chroma_data"
export BACKEND_URL="http://localhost:8000"
export LLM_MODEL="gpt-4o"
export EMBEDDING_MODEL="text-embedding-3-small"
# export ELEVENLABS_API_KEY="..."   # Uncomment if using ElevenLabs TTS

celery -A worker worker --loglevel=info --concurrency=2
```

---

### Terminal 5 — Frontend

```bash
cd frontend

npm install

cp .env.example .env
# .env already contains: VITE_API_BASE_URL=http://localhost:8000/api

npm run dev
# → http://localhost:5173
```

---

## Port Reference

| Port | Service | Notes |
|---|---|---|
| **5173** | Frontend (Vite dev server) | React dashboard |
| **8000** | Backend (uvicorn) | REST API; `/docs` → Swagger UI |
| **8001** | ChromaDB | Vector store HTTP API (container internal port 8000 → host 8001) |
| **5432** | PostgreSQL 16 | Primary database |
| **6379** | Redis 7 | Celery broker (DB 0) + result backend (DB 1) |
| **9000** | MinIO S3 API | Object storage for video files |
| **9001** | MinIO Web Console | Admin UI — `minioadmin` / `minioadmin` |

---

## API Reference

Full interactive docs: **http://localhost:8000/docs**

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/health` | Service health + PostgreSQL + Redis dependency checks |
| `GET` | `/api/pipelines` | List all pipelines |
| `POST` | `/api/pipelines` | Create a pipeline |
| `GET` | `/api/pipelines/{id}` | Get pipeline detail |
| `PUT` | `/api/pipelines/{id}` | Update a pipeline |
| `DELETE` | `/api/pipelines/{id}` | Delete a pipeline |
| `POST` | `/api/pipelines/{id}/toggle` | Activate or pause a pipeline |
| `POST` | `/api/pipelines/{id}/run` | Trigger immediate pipeline execution |
| `GET` | `/api/logs` | Query logs — params: `pipeline_id`, `status`, `stage`, `date_from`, `date_to`, `page`, `page_size` |
| `GET` | `/api/logs/{pipeline_id}` | Logs for a specific pipeline |
| `POST` | `/api/logs/internal` | Internal endpoint used by AI workers to write stage logs |
| `GET` | `/api/analytics/summary` | Aggregate stat cards — param: `days` (7/30/90) |
| `GET` | `/api/analytics/videos-over-time` | Daily video generation counts |
| `GET` | `/api/analytics/success-failure` | Daily success/failure breakdown |
| `GET` | `/api/analytics/posts-per-platform` | Post counts by platform |
| `GET` | `/api/analytics/top-sources` | Most-scraped source domains |
| `GET` | `/api/analytics/runtime-trend` | Average pipeline runtime per day |

---

## Pipeline Flow

When a pipeline runs (triggered manually via `/api/pipelines/{id}/run` or on schedule via Celery Beat), the backend dispatches the `run_pipeline` Celery task which executes these 10 stages sequentially inside `app/tasks/pipeline_task.py`:

```
[1]  SCRAPE       httpx (static pages) → Playwright fallback (JS-rendered pages)
                  Respects robots.txt. Returns raw HTML.

[2]  EXTRACT      trafilatura strips nav/footer/ads.
                  Returns title, body text, publish date.

[3]  EMBED        RecursiveCharacterTextSplitter (512 tokens, 50 overlap).
                  OpenAI text-embedding-3-small → ChromaDB collection
                  scoped to pipeline_id. Deduplicates by source_url.

[4]  SCRIPT       LangChain RetrievalQA (top-5 ChromaDB chunks) + GPT-4o.
                  Returns structured script JSON: title, scenes[], total_duration_seconds.

[5]  VIDEO        FFmpeg + stock footage (default) OR Runway / Pika / D-ID API.
                  Outputs per-scene MP4 clips (1080×1920 vertical).

[6]  AUDIO        ElevenLabs / OpenAI TTS / Google Cloud TTS.
                  Outputs per-scene MP3 files with duration metadata.

[7]  SYNC         Generates SRT subtitle file aligned to audio durations.
                  Max 42 chars/line, 2 lines max per entry.

[8]  RENDER       FFmpeg: concatenate scenes → mix audio → burn subtitles.
                  Uploads final MP4 to MinIO. Returns S3 URL.

[9]  VALIDATE     GPT-4o checks: subtitle↔script match, timing alignment,
                  duration compliance (30–60s), completeness, vertical format.
                  Fails the stage if any check fails.

[10] PUBLISH      Instagram Graph API (Reels) + YouTube Data API v3 (Shorts).
                  Stores post URLs in pipeline_runs.post_urls.
```

Each stage is wrapped by `execute_stage_with_retry` with exponential backoff: **5 s → 15 s → 45 s** (max 3 retries). The full execution log is written to the `pipeline_logs` table via `POST /api/logs/internal`.

---

## Production Deployment

### Environment changes for production

For production, replace Docker Compose service hostnames with your managed infrastructure endpoints:

```bash
DATABASE_URL=postgresql://user:strongpassword@your-rds-endpoint:5432/videopipeline
REDIS_URL=redis://your-elasticache-endpoint:6379/0
CELERY_BROKER_URL=redis://your-elasticache-endpoint:6379/0
CELERY_RESULT_BACKEND=redis://your-elasticache-endpoint:6379/1
S3_ENDPOINT=https://s3.amazonaws.com    # or omit for standard AWS S3
S3_ACCESS_KEY=<aws-iam-access-key>
S3_SECRET_KEY=<aws-iam-secret-key>
S3_BUCKET=your-production-bucket-name
CORS_ORIGINS=https://your-dashboard-domain.com
```

### Frontend — nginx production build

The `frontend/Dockerfile` contains a dedicated `production` stage that compiles the React app and serves it via Nginx on port 80:

```bash
docker build --target production -t ai-pipeline-frontend:prod ./frontend

docker run -p 80:80 \
  -e VITE_API_BASE_URL=https://api.your-domain.com/api \
  ai-pipeline-frontend:prod
```

Alternatively, run `npm run build` in `frontend/` and deploy the generated `dist/` directory to Vercel, Cloudflare Pages, or any static host.

### Backend API

```bash
docker build -t ai-pipeline-backend:prod ./backend

docker run -p 8000:8000 --env-file .env ai-pipeline-backend:prod
# Runs: uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Celery Worker — scale horizontally

```bash
# Scale by queue depth; run multiple replicas
docker run --env-file .env ai-pipeline-backend:prod \
  celery -A app.tasks.celery_app worker --loglevel=info --concurrency=8
```

### Celery Beat Scheduler — run exactly ONE instance

```bash
docker run --env-file .env ai-pipeline-backend:prod \
  celery -A app.tasks.celery_app beat --loglevel=info
```

### AI Worker

```bash
docker build -t ai-pipeline-ai-layer:prod ./ai-layer

docker run --env-file .env ai-pipeline-ai-layer:prod
# Runs: celery -A worker worker --loglevel=info --concurrency=2
```

### Database migrations — run before every backend deployment

```bash
docker run --env-file .env ai-pipeline-backend:prod alembic upgrade head
```

---

## Troubleshooting

### `celery-beat` container exits immediately: `ModuleNotFoundError: No module named 'django_celery_beat'`

**Cause:** `docker-compose.yml` specifies `--scheduler django_celery_beat.schedulers:DatabaseScheduler` but `django_celery_beat` is absent from `backend/requirements.txt`.

**Fix:** Edit `docker-compose.yml`, change the `celery-beat` command to:
```yaml
command: celery -A app.tasks.celery_app beat --loglevel=info
```
Then restart:
```bash
docker compose up --force-recreate celery-beat
```

---

### `alembic upgrade head` reports `relation "pipelines" already exists`

**Cause:** `app/main.py` calls `Base.metadata.create_all()` on startup which can pre-create tables before Alembic tracks them.

**Fix:** Stamp the current state so Alembic does not try to re-apply the migration:
```bash
docker compose exec backend alembic stamp head
```

---

### Backend or Celery worker exits with `could not connect to server` (PostgreSQL)

**Cause:** The `db` container is not yet healthy when the backend starts.

**Fix:** Restart the affected services after the database is ready:
```bash
docker compose restart backend celery-worker celery-beat
```

---

### AI worker exits with `Executable doesn't exist at ...` (Playwright)

**Cause:** Playwright browser binaries were not installed in the container, or the image was built without running `playwright install chromium`.

**Fix — Docker:**
```bash
docker compose build --no-cache ai-worker
docker compose up ai-worker
```

**Fix — local:**
```bash
cd ai-layer
source venv/bin/activate
playwright install chromium
```

---

### Frontend shows blank page or `Network Error` for all API calls

**Cause 1:** Backend is not running or `VITE_API_BASE_URL` is incorrect.

**Diagnose:**
```bash
curl http://localhost:8000/api/health
```

**Fix:** Ensure `frontend/.env` contains `VITE_API_BASE_URL=http://localhost:8000/api`, then restart:
```bash
# Docker
docker compose restart frontend

# Local
npm run dev    # inside frontend/
```

**Cause 2 (Docker):** The frontend container built without the `.env` variable because it was added after the first build.
```bash
docker compose build --no-cache frontend
docker compose up frontend
```

---

### ChromaDB: `Collection pipeline_<id> not found` error in AI worker

**Cause:** The `chroma_data` volume is empty or the collection was never created (no embeddings have been stored yet for this pipeline).

This is normal on a fresh pipeline — the `EmbeddingAgent` creates the collection on first run. Verify the `chroma_data` volume exists:
```bash
docker volume ls | grep chroma_data
```

For local dev, ensure the directory exists:
```bash
mkdir -p ai-layer/chroma_data
```

---

### MinIO: video upload fails with `NoSuchBucket`

**Cause:** The `videos` bucket does not exist on a fresh MinIO instance.

**Fix:** The storage service creates the bucket automatically on first upload. If it still fails, create it manually:
```bash
# Using the MinIO console (http://localhost:9001)
# Login: minioadmin / minioadmin → Create Bucket → "videos"

# Or via mc CLI:
docker run --rm --network host minio/mc \
  mc alias set local http://localhost:9000 minioadmin minioadmin && \
  mc mb local/videos
```

---

### `OPENAI_API_KEY` not found / HTTP 401 in AI worker logs

**Cause:** The key is not set in the environment the AI worker is reading.

**Verify:**
```bash
# Docker
docker compose exec ai-worker env | grep OPENAI_API_KEY

# Local
echo $OPENAI_API_KEY
```

Ensure the key is present in the root `.env` file (for Docker) or exported in the current shell (for local dev).

---

### First `docker compose up --build` is very slow

**Cause:** The `ai-layer` Dockerfile installs FFmpeg, Chromium, and heavy ML packages (`langchain`, `chromadb`, `openai`, `playwright`) — 5–10 minutes on first build.

**Speed up with BuildKit cache:**
```bash
DOCKER_BUILDKIT=1 docker compose build ai-worker
```

Pre-pull the base image to avoid repeated downloads:
```bash
docker pull python:3.11-slim
```

---

### Viewing logs for individual services

```bash
# Follow logs for a single service
docker compose logs -f backend
docker compose logs -f ai-worker
docker compose logs -f celery-worker
docker compose logs -f celery-beat

# Show all logs from the last hour
docker compose logs --since 1h

# Show last 200 lines from ai-worker
docker compose logs --tail 200 ai-worker
```

---

### Full reset (destroys all data)

```bash
docker compose down -v          # Removes containers AND volumes (pgdata, chromadata, miniodata)
docker compose up --build       # Fresh start
docker compose exec backend alembic upgrade head
```
