from pydantic import BaseModel
from typing import List


class AnalyticsSummary(BaseModel):
    total_videos_all_time: int
    total_videos_last_30d: int
    success_rate: float
    avg_runtime_ms: float
    total_posts_published: int


class DailyCount(BaseModel):
    date: str
    count: int


class DailySuccessFailure(BaseModel):
    date: str
    success: int
    failure: int


class PlatformCount(BaseModel):
    platform: str
    count: int


class SourceCount(BaseModel):
    domain: str
    count: int


class RuntimeTrend(BaseModel):
    date: str
    avg_runtime_ms: float
