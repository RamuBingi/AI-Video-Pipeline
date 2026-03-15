from pydantic import BaseModel, HttpUrl, field_validator
from typing import List, Dict, Optional
from uuid import UUID
from datetime import datetime


class PipelineCreate(BaseModel):
    name: str
    scraping_url: str
    frequency: str
    platforms: List[str]
    account_ids: Dict[str, str] = {}
    video_tool: str
    audio_tool: str
    language: str = "en"

    @field_validator("name")
    @classmethod
    def name_length(cls, v: str) -> str:
        if len(v) < 3 or len(v) > 100:
            raise ValueError("name must be 3–100 characters")
        return v

    @field_validator("frequency")
    @classmethod
    def valid_frequency(cls, v: str) -> str:
        allowed = {"1h", "6h", "12h", "24h", "weekly"}
        if v not in allowed:
            raise ValueError(f"frequency must be one of {allowed}")
        return v


class PipelineUpdate(BaseModel):
    name: Optional[str] = None
    scraping_url: Optional[str] = None
    frequency: Optional[str] = None
    platforms: Optional[List[str]] = None
    account_ids: Optional[Dict[str, str]] = None
    video_tool: Optional[str] = None
    audio_tool: Optional[str] = None
    language: Optional[str] = None


class PipelineResponse(BaseModel):
    id: UUID
    name: str
    scraping_url: str
    frequency: str
    platforms: List[str]
    account_ids: Dict[str, str]
    video_tool: str
    audio_tool: str
    language: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    last_run_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class PipelineRunResponse(BaseModel):
    id: UUID
    pipeline_id: UUID
    status: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    video_url: Optional[str] = None
    post_urls: Optional[Dict] = None
    error_message: Optional[str] = None

    model_config = {"from_attributes": True}
