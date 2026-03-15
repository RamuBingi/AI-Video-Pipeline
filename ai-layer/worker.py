"""
Celery worker entry point for the AI layer.
This worker consumes tasks dispatched by the backend.
"""
from celery import Celery
from config import config

worker = Celery(
    "ai_layer_worker",
    broker=config.redis_url,
    backend=config.redis_url.replace(":6379/0", ":6379/1"),
)

worker.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)

if __name__ == "__main__":
    worker.start()
