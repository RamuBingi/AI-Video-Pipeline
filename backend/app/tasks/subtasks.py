import time
import logging

logger = logging.getLogger(__name__)


class PipelineStageError(Exception):
    def __init__(self, stage: str, message: str):
        self.stage = stage
        super().__init__(f"Stage '{stage}' failed: {message}")


class PipelineLogger:
    """Sends structured logs to the backend's internal log endpoint."""

    def __init__(self, run_id: str, pipeline_id: str, backend_url: str):
        self.run_id = run_id
        self.pipeline_id = pipeline_id
        self.backend_url = backend_url

    def log(
        self,
        stage: str,
        status: str,
        message: str,
        duration_ms: int = 0,
        retry_count: int = 0,
    ) -> None:
        import httpx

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
            logger.warning(f"Failed to write log: {e}")


def execute_stage_with_retry(
    run_id: str,
    pipeline_id: str,
    stage_name: str,
    agent,
    context: dict,
    backend_url: str,
    max_retries: int = 3,
) -> dict:
    """
    Execute a pipeline stage with exponential backoff retry.
    Returns the merged context dict on success.
    Raises PipelineStageError after max_retries are exhausted.
    """
    pipeline_logger = PipelineLogger(run_id, pipeline_id, backend_url)

    for attempt in range(max_retries + 1):
        start = time.time()
        try:
            result = agent.run(context)
            duration_ms = int((time.time() - start) * 1000)
            pipeline_logger.log(stage_name, "success", "Completed successfully", duration_ms, attempt)
            return {**context, **result}

        except Exception as e:
            duration_ms = int((time.time() - start) * 1000)

            if attempt < max_retries:
                backoff = 5 * (3 ** attempt)  # 5s, 15s, 45s
                msg = f"Attempt {attempt + 1} failed: {e}. Retrying in {backoff}s"
                logger.warning(f"[{stage_name}] {msg}")
                pipeline_logger.log(stage_name, "retrying", msg, duration_ms, attempt + 1)
                time.sleep(backoff)
            else:
                msg = f"All {max_retries} retries exhausted: {e}"
                logger.error(f"[{stage_name}] {msg}")
                pipeline_logger.log(stage_name, "failed", msg, duration_ms, attempt + 1)
                raise PipelineStageError(stage_name, str(e))
