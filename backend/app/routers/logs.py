from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from typing import List, Optional
from uuid import UUID
from datetime import datetime

from app.database import get_db
from app.models.log import PipelineLog
from app.models.pipeline import Pipeline
from app.schemas.log import LogResponse, PaginatedLogs, LogCreate

router = APIRouter()


def _build_log_response(log: PipelineLog, pipeline_name: str) -> LogResponse:
    return LogResponse(
        id=log.id,
        run_id=log.run_id,
        pipeline_id=log.pipeline_id,
        pipeline_name=pipeline_name,
        stage=log.stage,
        status=log.status,
        message=log.message,
        retry_count=log.retry_count,
        duration_ms=log.duration_ms,
        created_at=log.created_at,
    )


@router.get("", response_model=PaginatedLogs)
def query_logs(
    db: Session = Depends(get_db),
    pipeline_id: Optional[List[UUID]] = Query(default=None),
    status: Optional[List[str]] = Query(default=None),
    stage: Optional[List[str]] = Query(default=None),
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200),
):
    filters = []
    if pipeline_id:
        filters.append(PipelineLog.pipeline_id.in_(pipeline_id))
    if status:
        filters.append(PipelineLog.status.in_(status))
    if stage:
        filters.append(PipelineLog.stage.in_(stage))
    if date_from:
        filters.append(PipelineLog.created_at >= date_from)
    if date_to:
        filters.append(PipelineLog.created_at <= date_to)

    q = db.query(PipelineLog, Pipeline.name.label("pipeline_name")).join(
        Pipeline, PipelineLog.pipeline_id == Pipeline.id
    )
    if filters:
        q = q.filter(and_(*filters))

    total = q.count()
    rows = q.order_by(desc(PipelineLog.created_at)).offset((page - 1) * page_size).limit(page_size).all()

    items = [_build_log_response(log, name) for log, name in rows]
    return PaginatedLogs(items=items, total=total, page=page, page_size=page_size)


@router.get("/{pipeline_id}", response_model=PaginatedLogs)
def logs_for_pipeline(
    pipeline_id: UUID,
    db: Session = Depends(get_db),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200),
):
    pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    pipeline_name = pipeline.name if pipeline else ""

    q = db.query(PipelineLog).filter(PipelineLog.pipeline_id == pipeline_id)
    total = q.count()
    rows = q.order_by(desc(PipelineLog.created_at)).offset((page - 1) * page_size).limit(page_size).all()

    items = [_build_log_response(log, pipeline_name) for log in rows]
    return PaginatedLogs(items=items, total=total, page=page, page_size=page_size)


@router.post("/internal", status_code=201)
def create_log_entry(payload: LogCreate, db: Session = Depends(get_db)):
    """Internal endpoint used by AI workers to write logs."""
    log = PipelineLog(
        run_id=payload.run_id,
        pipeline_id=payload.pipeline_id,
        stage=payload.stage,
        status=payload.status,
        message=payload.message,
        duration_ms=payload.duration_ms,
        retry_count=payload.retry_count,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return {"id": str(log.id)}
