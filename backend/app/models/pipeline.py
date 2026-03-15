import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.database import Base


class Pipeline(Base):
    __tablename__ = "pipelines"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), unique=True, nullable=False)
    scraping_url = Column(Text, nullable=False)
    frequency = Column(String(20), nullable=False)
    platforms = Column(JSONB, nullable=False, default=list)
    account_ids = Column(JSONB, nullable=False, default=dict)
    video_tool = Column(String(50), nullable=False)
    audio_tool = Column(String(50), nullable=False)
    language = Column(String(10), nullable=False, default="en")
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    runs = relationship("PipelineRun", back_populates="pipeline", cascade="all, delete-orphan")
    logs = relationship("PipelineLog", back_populates="pipeline", cascade="all, delete-orphan")


class PipelineRun(Base):
    __tablename__ = "pipeline_runs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    pipeline_id = Column(UUID(as_uuid=True), ForeignKey("pipelines.id", ondelete="CASCADE"), nullable=False)
    status = Column(String(20), nullable=False, default="pending")  # pending, running, success, failed
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    video_url = Column(Text, nullable=True)
    post_urls = Column(JSONB, nullable=True)
    error_message = Column(Text, nullable=True)

    pipeline = relationship("Pipeline", back_populates="runs")
    logs = relationship("PipelineLog", back_populates="run", cascade="all, delete-orphan")
