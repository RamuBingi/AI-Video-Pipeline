"""
Pipeline logger — sends structured log entries to the backend API.
"""
import logging
import time
from typing import Optional

import httpx

logger = logging.getLogger(__name__)


class PipelineLogger:
    """
    Centralized logger for pipeline stage execution.
    Writes to the backend's /api/logs/internal endpoint.
    """

    def __init__(self, run_id: str, pipeline_id: str, backend_url: Optional[str] = None):
        self.run_id = run_id
        self.pipeline_id = pipeline_id
        import os
        self.backend_url = backend_url or os.environ.get("BACKEND_URL", "http://localhost:8000")

    def log(
        self,
        stage: str,
        status: str,
        message: str,
        duration_ms: int = 0,
        retry_count: int = 0,
    ) -> None:
        """Send a log entry to the backend."""
        # Also log locally
        log_fn = logger.info if status == "success" else logger.warning if status == "retrying" else logger.error
        log_fn(f"[{stage}] [{status}] {message} ({duration_ms}ms, retry={retry_count})")

        try:
            httpx.post(
                f"{self.backend_url}/api/logs/internal",
                json={
                    "run_id": self.run_id,
                    "pipeline_id": self.pipeline_id,
                    "stage": stage,
                    "status": status,
                    "message": message,
                    "duration_ms": duration_ms,
                    "retry_count": retry_count,
                },
                timeout=5.0,
            )
        except Exception as e:
            logger.warning(f"Failed to write pipeline log to backend: {e}")
