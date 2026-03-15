import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    openai_api_key: str = os.environ.get("OPENAI_API_KEY", "")
    anthropic_api_key: str = os.environ.get("ANTHROPIC_API_KEY", "")
    elevenlabs_api_key: str = os.environ.get("ELEVENLABS_API_KEY", "")
    chroma_persist_dir: str = os.environ.get("CHROMA_PERSIST_DIR", "./chroma_data")
    database_url: str = os.environ.get("DATABASE_URL", "postgresql://user:pass@localhost:5432/videopipeline")
    redis_url: str = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
    s3_endpoint: str = os.environ.get("S3_ENDPOINT", "http://localhost:9000")
    s3_access_key: str = os.environ.get("S3_ACCESS_KEY", "minioadmin")
    s3_secret_key: str = os.environ.get("S3_SECRET_KEY", "minioadmin")
    s3_bucket: str = os.environ.get("S3_BUCKET", "videos")
    backend_url: str = os.environ.get("BACKEND_URL", "http://localhost:8000")
    llm_model: str = os.environ.get("LLM_MODEL", "gpt-4o")
    embedding_model: str = os.environ.get("EMBEDDING_MODEL", "text-embedding-3-small")


config = Config()
