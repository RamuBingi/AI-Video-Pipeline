# Backend — AI Video Pipeline API

FastAPI REST API with Celery task queue and Celery Beat scheduler. Manages pipeline configs, orchestrates AI worker tasks, stores logs, and exposes analytics.

## Prerequisites

- Python 3.11+
- PostgreSQL 16+
- Redis 7+
- Docker (for containerized development)

## Environment Variables

| Variable | Description | Default | Required |
|---|---|---|---|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://user:pass@localhost:5432/videopipeline` | Yes |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` | Yes |
| `CELERY_BROKER_URL` | Celery broker (Redis) | `redis://localhost:6379/0` | Yes |
| `CELERY_RESULT_BACKEND` | Celery result backend | `redis://localhost:6379/1` | Yes |
| `S3_ENDPOINT` | MinIO/S3 endpoint | `http://localhost:9000` | Yes |
| `S3_ACCESS_KEY` | S3 access key | `minioadmin` | Yes |
| `S3_SECRET_KEY` | S3 secret key | `minioadmin` | Yes |
| `S3_BUCKET` | Video storage bucket | `videos` | Yes |
| `CORS_ORIGINS` | Allowed CORS origins (comma-separated) | `http://localhost:5173` | Yes |
| `AI_LAYER_URL` | URL to the AI layer worker API | `http://localhost:8001` | Yes |

## Local Development Setup

```bash
# Create virtualenv
python -m venv venv
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
# Edit .env with your settings

# Run database migrations
alembic upgrade head

# Start the API server
uvicorn app.main:app --reload --port 8000

# In another terminal — start Celery worker
celery -A app.tasks.celery_app worker --loglevel=info

# In another terminal — start Celery Beat scheduler
celery -A app.tasks.celery_app beat --loglevel=info
```

## Docker Build & Run

```bash
# Build image
docker build -t ai-pipeline-backend .

# Run API server
docker run -p 8000:8000 --env-file .env ai-pipeline-backend

# Run Celery worker
docker run --env-file .env ai-pipeline-backend \
  celery -A app.tasks.celery_app worker --loglevel=info

# Or use Docker Compose from root
docker compose up backend celery-worker celery-beat
```

## API Documentation

Once running, visit: http://localhost:8000/docs

## Project Structure

```
app/
├── main.py           # FastAPI entry point
├── config.py         # Pydantic settings
├── database.py       # SQLAlchemy engine & session
├── models/           # SQLAlchemy ORM models
│   ├── pipeline.py
│   ├── log.py
│   └── analytics.py
├── schemas/          # Pydantic request/response schemas
│   ├── pipeline.py
│   ├── log.py
│   └── analytics.py
├── routers/          # FastAPI route handlers
│   ├── pipelines.py  # CRUD + toggle + run
│   ├── logs.py       # Filtered log queries + internal write
│   ├── analytics.py  # Aggregated metrics
│   └── health.py     # Health check
├── services/         # Business logic
│   ├── pipeline_service.py
│   ├── scheduler_service.py
│   ├── platform_service.py
│   └── storage_service.py
└── tasks/            # Celery tasks
    ├── celery_app.py
    ├── pipeline_task.py
    └── subtasks.py
alembic/              # Database migrations
```

## Testing

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest tests/
```

## Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```
