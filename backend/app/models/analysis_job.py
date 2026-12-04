from datetime import datetime
from sqlalchemy import String, DateTime, Float, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.base import Base


from sqlalchemy import Column, String
from sqlalchemy.dialects.postgresql import JSONB

class AnalysisJob(Base):

    analysis_type = Column(
        String(20),
        nullable=False,
        default="demo",
        server_default="demo",
    )

    repository_config = Column(
        JSONB,
        nullable=True,
    )


    __tablename__ = "analysis_jobs"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    name: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30), default="pending", nullable=False
    )

    expected_rps: Mapped[float] = mapped_column(
        Float, nullable=False
    )

    hourly_replica_cost: Mapped[float] = mapped_column(
        Float, nullable=False
    )

    error_message: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )