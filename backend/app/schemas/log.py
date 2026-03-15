from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from datetime import datetime


class LogCreate(BaseModel):
    run_id: UUID
    pipeline_id: UUID
    stage: str
    status: str
    message: str
    duration_ms: int = 0
    retry_count: int = 0


class LogResponse(BaseModel):
    id: UUID
    run_id: UUID
    pipeline_id: UUID
    pipeline_name: str = ""
    stage: str
    status: str
    message: str
    retry_count: int
    duration_ms: int
    created_at: datetime

    model_config = {"from_attributes": True}


class PaginatedLogs(BaseModel):
    items: List[LogResponse]
    total: int
    page: int
    page_size: int
