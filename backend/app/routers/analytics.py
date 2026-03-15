from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, cast, Date
from datetime import datetime, timedelta
from typing import List
from urllib.parse import urlparse

from app.database import get_db
from app.models.pipeline import Pipeline, PipelineRun
from app.models.log import PipelineLog
from app.schemas.analytics import (
    AnalyticsSummary,
    DailyCount,
    DailySuccessFailure,
    PlatformCount,
    SourceCount,
    RuntimeTrend,
)

router = APIRouter()


def _date_range(days: int):
    end = datetime.utcnow()
    start = end - timedelta(days=days)
    return start, end


@router.get("/summary", response_model=AnalyticsSummary)
def analytics_summary(days: int = Query(default=30, ge=7, le=365), db: Session = Depends(get_db)):
    start, end = _date_range(days)

    total_all = db.query(func.count(PipelineRun.id)).filter(PipelineRun.status == "success").scalar() or 0
    total_30d = (
        db.query(func.count(PipelineRun.id))
        .filter(PipelineRun.status == "success", PipelineRun.started_at >= start)
        .scalar()
        or 0
    )

    total_runs = db.query(func.count(PipelineRun.id)).filter(PipelineRun.started_at >= start).scalar() or 1
    success_runs = (
        db.query(func.count(PipelineRun.id))
        .filter(PipelineRun.status == "success", PipelineRun.started_at >= start)
        .scalar()
        or 0
    )
    success_rate = success_runs / total_runs if total_runs > 0 else 0.0

    avg_runtime = (
        db.query(
            func.avg(
                func.extract("epoch", PipelineRun.completed_at - PipelineRun.started_at) * 1000
            )
        )
        .filter(PipelineRun.status == "success", PipelineRun.completed_at.isnot(None), PipelineRun.started_at >= start)
        .scalar()
        or 0.0
    )

    total_posts = (
        db.query(func.count(PipelineLog.id))
        .filter(PipelineLog.stage == "publish", PipelineLog.status == "success")
        .scalar()
        or 0
    )

    return AnalyticsSummary(
        total_videos_all_time=total_all,
        total_videos_last_30d=total_30d,
        success_rate=round(float(success_rate), 4),
        avg_runtime_ms=round(float(avg_runtime), 0),
        total_posts_published=total_posts,
    )


@router.get("/videos-over-time", response_model=List[DailyCount])
def videos_over_time(days: int = Query(default=30), db: Session = Depends(get_db)):
    start, _ = _date_range(days)
    rows = (
        db.query(cast(PipelineRun.started_at, Date).label("date"), func.count().label("count"))
        .filter(PipelineRun.status == "success", PipelineRun.started_at >= start)
        .group_by(cast(PipelineRun.started_at, Date))
        .order_by("date")
        .all()
    )
    return [DailyCount(date=str(r.date), count=r.count) for r in rows]


@router.get("/success-failure", response_model=List[DailySuccessFailure])
def success_failure(days: int = Query(default=30), db: Session = Depends(get_db)):
    start, _ = _date_range(days)
    rows = (
        db.query(
            cast(PipelineRun.started_at, Date).label("date"),
            PipelineRun.status,
            func.count().label("count"),
        )
        .filter(PipelineRun.started_at >= start)
        .group_by(cast(PipelineRun.started_at, Date), PipelineRun.status)
        .order_by("date")
        .all()
    )

    by_date: dict = {}
    for r in rows:
        d = str(r.date)
        if d not in by_date:
            by_date[d] = {"success": 0, "failure": 0}
        if r.status == "success":
            by_date[d]["success"] = r.count
        elif r.status == "failed":
            by_date[d]["failure"] = r.count

    return [DailySuccessFailure(date=d, **v) for d, v in sorted(by_date.items())]


@router.get("/posts-per-platform", response_model=List[PlatformCount])
def posts_per_platform(days: int = Query(default=30), db: Session = Depends(get_db)):
    # Count from publish logs' message field — message contains JSON with platform info
    # Simplified: join with pipeline to count platforms configured
    start, _ = _date_range(days)
    pipelines = db.query(Pipeline).all()
    counts: dict = {}
    for p in pipelines:
        for platform in (p.platforms or []):
            successful = (
                db.query(func.count(PipelineLog.id))
                .filter(
                    PipelineLog.pipeline_id == p.id,
                    PipelineLog.stage == "publish",
                    PipelineLog.status == "success",
                    PipelineLog.created_at >= start,
                )
                .scalar()
                or 0
            )
            counts[platform] = counts.get(platform, 0) + successful

    return [PlatformCount(platform=k, count=v) for k, v in sorted(counts.items(), key=lambda x: -x[1])]


@router.get("/top-sources", response_model=List[SourceCount])
def top_sources(days: int = Query(default=30), db: Session = Depends(get_db)):
    start, _ = _date_range(days)
    rows = (
        db.query(PipelineLog.message, func.count().label("count"))
        .filter(PipelineLog.stage == "scrape", PipelineLog.status == "success", PipelineLog.created_at >= start)
        .group_by(PipelineLog.message)
        .order_by(desc("count"))
        .limit(20)
        .all()
    )

    domain_counts: dict = {}
    for r in rows:
        try:
            domain = urlparse(r.message).netloc or r.message
        except Exception:
            domain = r.message
        domain_counts[domain] = domain_counts.get(domain, 0) + r.count

    sorted_items = sorted(domain_counts.items(), key=lambda x: -x[1])[:10]
    return [SourceCount(domain=d, count=c) for d, c in sorted_items]


@router.get("/runtime-trend", response_model=List[RuntimeTrend])
def runtime_trend(days: int = Query(default=30), db: Session = Depends(get_db)):
    start, _ = _date_range(days)
    rows = (
        db.query(
            cast(PipelineRun.started_at, Date).label("date"),
            func.avg(
                func.extract("epoch", PipelineRun.completed_at - PipelineRun.started_at) * 1000
            ).label("avg_ms"),
        )
        .filter(PipelineRun.status == "success", PipelineRun.completed_at.isnot(None), PipelineRun.started_at >= start)
        .group_by(cast(PipelineRun.started_at, Date))
        .order_by("date")
        .all()
    )
    return [RuntimeTrend(date=str(r.date), avg_runtime_ms=round(float(r.avg_ms or 0), 0)) for r in rows]
