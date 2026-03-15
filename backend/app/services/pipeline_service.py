from sqlalchemy.orm import Session
from sqlalchemy import desc
from uuid import UUID
from typing import Optional, List

from app.models.pipeline import Pipeline, PipelineRun
from app.schemas.pipeline import PipelineCreate, PipelineUpdate


def list_pipelines(db: Session) -> List[Pipeline]:
    pipelines = db.query(Pipeline).order_by(desc(Pipeline.created_at)).all()
    for p in pipelines:
        # Attach last_run_at from most recent run
        last_run = (
            db.query(PipelineRun)
            .filter(PipelineRun.pipeline_id == p.id)
            .order_by(desc(PipelineRun.started_at))
            .first()
        )
        p.last_run_at = last_run.started_at if last_run else None
    return pipelines


def get_pipeline(db: Session, pipeline_id: UUID) -> Optional[Pipeline]:
    return db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()


def create_pipeline(db: Session, payload: PipelineCreate) -> Pipeline:
    pipeline = Pipeline(**payload.model_dump())
    db.add(pipeline)
    db.commit()
    db.refresh(pipeline)
    return pipeline


def update_pipeline(db: Session, pipeline: Pipeline, payload: PipelineUpdate) -> Pipeline:
    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(pipeline, key, value)
    db.commit()
    db.refresh(pipeline)
    return pipeline


def delete_pipeline(db: Session, pipeline: Pipeline) -> None:
    db.delete(pipeline)
    db.commit()


def toggle_pipeline(db: Session, pipeline: Pipeline) -> Pipeline:
    pipeline.is_active = not pipeline.is_active
    db.commit()
    db.refresh(pipeline)
    return pipeline


def create_pipeline_run(db: Session, pipeline_id: UUID) -> PipelineRun:
    run = PipelineRun(pipeline_id=pipeline_id, status="running")
    db.add(run)
    db.commit()
    db.refresh(run)
    return run


def finalize_pipeline_run(
    db: Session, run: PipelineRun, status: str,
    video_url: Optional[str] = None,
    post_urls: Optional[dict] = None,
    error_message: Optional[str] = None,
) -> PipelineRun:
    from datetime import datetime
    run.status = status
    run.completed_at = datetime.utcnow()
    run.video_url = video_url
    run.post_urls = post_urls
    run.error_message = error_message
    db.commit()
    db.refresh(run)
    return run
