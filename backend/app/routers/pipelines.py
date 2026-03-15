from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from app.database import get_db
from app.models.pipeline import Pipeline, PipelineRun
from app.schemas.pipeline import PipelineCreate, PipelineUpdate, PipelineResponse
from app.services.pipeline_service import (
    get_pipeline,
    list_pipelines,
    create_pipeline,
    update_pipeline,
    delete_pipeline,
    toggle_pipeline,
)
from app.services.scheduler_service import schedule_pipeline, unschedule_pipeline
from app.tasks.celery_app import celery_app

router = APIRouter()


@router.get("", response_model=List[PipelineResponse])
def list_all_pipelines(db: Session = Depends(get_db)):
    return list_pipelines(db)


@router.get("/{pipeline_id}", response_model=PipelineResponse)
def get_one_pipeline(pipeline_id: UUID, db: Session = Depends(get_db)):
    pipeline = get_pipeline(db, pipeline_id)
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    return pipeline


@router.post("", response_model=PipelineResponse, status_code=status.HTTP_201_CREATED)
def create_new_pipeline(payload: PipelineCreate, db: Session = Depends(get_db)):
    pipeline = create_pipeline(db, payload)
    if pipeline.is_active:
        schedule_pipeline(str(pipeline.id), pipeline.frequency)
    return pipeline


@router.put("/{pipeline_id}", response_model=PipelineResponse)
def update_existing_pipeline(pipeline_id: UUID, payload: PipelineUpdate, db: Session = Depends(get_db)):
    pipeline = get_pipeline(db, pipeline_id)
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    updated = update_pipeline(db, pipeline, payload)
    # Re-register schedule with potentially updated frequency
    if updated.is_active:
        schedule_pipeline(str(updated.id), updated.frequency)
    return updated


@router.delete("/{pipeline_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_one_pipeline(pipeline_id: UUID, db: Session = Depends(get_db)):
    pipeline = get_pipeline(db, pipeline_id)
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    unschedule_pipeline(str(pipeline_id))
    delete_pipeline(db, pipeline)


@router.post("/{pipeline_id}/toggle", response_model=PipelineResponse)
def toggle_one_pipeline(pipeline_id: UUID, db: Session = Depends(get_db)):
    pipeline = get_pipeline(db, pipeline_id)
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    updated = toggle_pipeline(db, pipeline)
    if updated.is_active:
        schedule_pipeline(str(updated.id), updated.frequency)
    else:
        unschedule_pipeline(str(updated.id))
    return updated


@router.post("/{pipeline_id}/run", status_code=status.HTTP_202_ACCEPTED)
def run_pipeline_now(pipeline_id: UUID, db: Session = Depends(get_db)):
    pipeline = get_pipeline(db, pipeline_id)
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    celery_app.send_task("app.tasks.pipeline_task.run_pipeline", args=[str(pipeline_id)])
    return {"message": "Pipeline run triggered", "pipeline_id": str(pipeline_id)}
