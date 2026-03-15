# AI Layer — Pipeline Workers

Python AI workers that execute the 10-stage pipeline: scraping, content extraction, vector embedding, RAG-based script generation, video/audio generation, subtitle synchronization, rendering, validation, and social publishing.

## Prerequisites

- Python 3.11+
- FFmpeg (for video rendering)
- Redis (Celery broker)
- API keys: OpenAI (LLM + embeddings), ElevenLabs or other TTS provider

## Environment Variables

| Variable | Description | Default | Required |
|---|---|---|---|
| `OPENAI_API_KEY` | OpenAI API key | — | Yes |
| `ANTHROPIC_API_KEY` | Anthropic API key (optional LLM) | — | No |
| `ELEVENLABS_API_KEY` | ElevenLabs TTS API key | — | No |
| `CHROMA_PERSIST_DIR` | ChromaDB persistence directory | `./chroma_data` | Yes |
| `DATABASE_URL` | PostgreSQL connection string | — | Yes |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` | Yes |
| `S3_ENDPOINT` | S3/MinIO endpoint | `http://localhost:9000` | Yes |
| `S3_ACCESS_KEY` | S3 access key | `minioadmin` | Yes |
| `S3_SECRET_KEY` | S3 secret key | `minioadmin` | Yes |
| `S3_BUCKET` | S3 bucket name | `videos` | Yes |
| `BACKEND_URL` | Backend API URL for log shipping | `http://localhost:8000` | Yes |
| `LLM_MODEL` | LLM model name | `gpt-4o` | No |
| `EMBEDDING_MODEL` | Embedding model name | `text-embedding-3-small` | No |
| `INSTAGRAM_ACCESS_TOKEN` | Instagram Graph API token | — | No |
| `YOUTUBE_CLIENT_ID` | YouTube OAuth2 client ID | — | No |
| `YOUTUBE_CLIENT_SECRET` | YouTube OAuth2 client secret | — | No |
| `YOUTUBE_REFRESH_TOKEN` | YouTube OAuth2 refresh token | — | No |

## Local Development Setup

```bash
# Create virtualenv
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Copy environment file
cp .env.example .env

# Start AI layer worker
celery -A worker worker --loglevel=info
```

## Docker Build & Run

```bash
docker build -t ai-pipeline-ai-layer .
docker run --env-file .env ai-pipeline-ai-layer

# Or via Docker Compose from root
docker compose up ai-worker
```

## Agent Pipeline

```
ScrapingAgent → ExtractionAgent → EmbeddingAgent → ScriptAgent (RAG)
              → VideoAgent → AudioAgent → SyncAgent
              → RenderAgent → ValidationAgent → PublishAgent
```

Each agent implements `BaseAgent.run(input_data) -> dict` and merges outputs into the shared pipeline context.

## Project Structure

```
agents/
├── base_agent.py          # Abstract base with run() interface
├── scraping_agent.py      # httpx + Playwright
├── extraction_agent.py    # trafilatura content extraction
├── embedding_agent.py     # ChromaDB chunk storage
├── script_agent.py        # RAG-based script generation
├── video_agent.py         # FFmpeg/API video generation + rendering
├── audio_agent.py         # TTS audio generation
├── sync_agent.py          # SRT subtitle generation
├── validation_agent.py    # LLM-based QA validation
└── publish_agent.py       # Social platform publishing
chains/
├── rag_chain.py           # LangChain RAG chain
└── validation_chain.py    # LangChain validation chain
prompts/
├── script_generation.py
├── scene_planning.py
├── subtitle_generation.py
└── validation.py
tools/
├── scraper.py
├── video_tools.py
├── audio_tools.py
└── platform_tools.py
vectorstore/
├── chroma_store.py        # ChromaDB (default)
└── pinecone_store.py      # Pinecone (optional, production)
utils/
└── logger.py              # Pipeline stage logger
```

## Testing

```bash
pip install pytest pytest-asyncio
pytest tests/
```
