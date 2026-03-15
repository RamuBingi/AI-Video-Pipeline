import logging
from datetime import datetime

from app.tasks.celery_app import celery_app
from app.tasks.subtasks import execute_stage_with_retry, PipelineStageError
from app.config import settings

logger = logging.getLogger(__name__)

BACKEND_URL = settings.ai_layer_url


@celery_app.task(bind=True, max_retries=0, name="app.tasks.pipeline_task.run_pipeline")
def run_pipeline(self, pipeline_id: str):
    """
    Main Celery task that orchestrates the full AI video pipeline.
    Executes all 10 stages sequentially, logging progress to PostgreSQL.
    """
    from app.database import SessionLocal
    from app.services.pipeline_service import create_pipeline_run, finalize_pipeline_run, get_pipeline
    from uuid import UUID

    db = SessionLocal()
    try:
        pipeline = get_pipeline(db, UUID(pipeline_id))
        if not pipeline:
            logger.error(f"Pipeline {pipeline_id} not found")
            return

        pipeline_config = {
            "id": str(pipeline.id),
            "name": pipeline.name,
            "scraping_url": pipeline.scraping_url,
            "frequency": pipeline.frequency,
            "platforms": pipeline.platforms,
            "account_ids": pipeline.account_ids,
            "video_tool": pipeline.video_tool,
            "audio_tool": pipeline.audio_tool,
            "language": pipeline.language,
        }

        run = create_pipeline_run(db, pipeline.id)
        run_id = str(run.id)

        logger.info(f"Starting pipeline run {run_id} for pipeline {pipeline_id}")

        # Import agents lazily to avoid circular imports
        from app.tasks._agent_imports import get_stage_agents

        stages = get_stage_agents()
        context = {"config": pipeline_config}

        for stage_name, agent_instance in stages:
            context = execute_stage_with_retry(
                run_id=run_id,
                pipeline_id=pipeline_id,
                stage_name=stage_name,
                agent=agent_instance,
                context=context,
                backend_url=settings.ai_layer_url,
            )

        # Finalize with success
        finalize_pipeline_run(
            db,
            run,
            status="success",
            video_url=context.get("final_video_url"),
            post_urls=context.get("post_urls"),
        )
        logger.info(f"Pipeline run {run_id} completed successfully")

    except PipelineStageError as e:
        logger.error(f"Pipeline run failed at stage {e.stage}: {e}")
        if "run" in dir():
            finalize_pipeline_run(db, run, status="failed", error_message=str(e))
    except Exception as e:
        logger.exception(f"Unexpected error in pipeline {pipeline_id}: {e}")
        if "run" in dir():
            finalize_pipeline_run(db, run, status="failed", error_message=str(e))
    finally:
        db.close()
