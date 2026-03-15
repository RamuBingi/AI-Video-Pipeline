# Data Layer — AI Video Pipeline

Docker Compose configuration for all data services: PostgreSQL, Redis, ChromaDB, and MinIO.

## Prerequisites

- Docker 24+
- Docker Compose v2

## Services

| Service | Port | Description |
|---|---|---|
| PostgreSQL 16 | 5432 | Pipeline configs, runs, logs |
| Redis 7 | 6379 | Celery broker + cache |
| ChromaDB | 8001 | Vector embeddings store |
| MinIO | 9000 / 9001 | Video asset object storage (S3-compatible) |

## Environment Variables

| Variable | Description | Default | Required |
|---|---|---|---|
| `POSTGRES_DB` | Database name | `videopipeline` | Yes |
| `POSTGRES_USER` | PostgreSQL user | `user` | Yes |
| `POSTGRES_PASSWORD` | PostgreSQL password | `pass` | Yes |
| `MINIO_ROOT_USER` | MinIO admin username | `minioadmin` | Yes |
| `MINIO_ROOT_PASSWORD` | MinIO admin password | `minioadmin` | Yes |

## Local Development Setup

```bash
# Start data services
docker compose up -d

# Verify services are running
docker compose ps

# Check PostgreSQL connection
docker compose exec db psql -U user -d videopipeline -c "SELECT version();"

# Open MinIO console
# http://localhost:9001 (user: minioadmin / password: minioadmin)

# Stop services
docker compose down

# Stop and remove volumes (WARNING: destroys all data)
docker compose down -v
```

## Data Persistence

All data is stored in named Docker volumes:
- `pgdata` — PostgreSQL data
- `chromadata` — ChromaDB embeddings
- `miniodata` — Video assets

## Production Notes

- Replace PostgreSQL with a managed service (AWS RDS, Cloud SQL, Azure Database for PostgreSQL).
- Replace Redis with a managed service (AWS ElastiCache, Google Memorystore).
- Replace MinIO with Amazon S3 + CloudFront for video delivery.
- Replace ChromaDB with Pinecone for high-scale vector search.
- Enable automated backups for PostgreSQL and S3.
