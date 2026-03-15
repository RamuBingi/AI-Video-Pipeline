from app.tasks.celery_app import celery_app

FREQUENCY_MAP = {
    "1h": 3600,
    "6h": 21600,
    "12h": 43200,
    "24h": 86400,
    "weekly": 604800,
}


def parse_frequency(frequency: str) -> int:
    return FREQUENCY_MAP.get(frequency, 86400)


def schedule_pipeline(pipeline_id: str, frequency: str) -> None:
    interval_seconds = parse_frequency(frequency)
    celery_app.conf.beat_schedule[f"pipeline-{pipeline_id}"] = {
        "task": "app.tasks.pipeline_task.run_pipeline",
        "schedule": interval_seconds,
        "args": [pipeline_id],
    }


def unschedule_pipeline(pipeline_id: str) -> None:
    celery_app.conf.beat_schedule.pop(f"pipeline-{pipeline_id}", None)
