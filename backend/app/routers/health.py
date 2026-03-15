from fastapi import APIRouter
from sqlalchemy import text
from app.database import SessionLocal
import redis as redis_lib
from app.config import settings

router = APIRouter()


@router.get("/health")
def health_check():
    checks = {}

    # PostgreSQL
    try:
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))
        checks["postgres"] = "ok"
    except Exception as e:
        checks["postgres"] = f"error: {e}"

    # Redis
    try:
        r = redis_lib.from_url(settings.redis_url)
        r.ping()
        checks["redis"] = "ok"
    except Exception as e:
        checks["redis"] = f"error: {e}"

    all_ok = all(v == "ok" for v in checks.values())
    return {"status": "healthy" if all_ok else "degraded", "checks": checks}
