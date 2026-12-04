from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.analysis_job import AnalysisJob
from backend.app.schemas.analysis_job import AnalysisJobCreate


def create_analysis_job(
    db: Session,
    data: AnalysisJobCreate,
) -> AnalysisJob:

    job = AnalysisJob(
        analysis_type=data.analysis_type,
        repository_config=(
            data.repository_config.model_dump(mode='json')
            if data.repository_config is not None else None
        ),
        name=data.name,
        expected_rps=data.expected_rps,
        hourly_replica_cost=data.hourly_replica_cost,
        status="pending",
    )

    db.add(job)
    db.commit()
    db.refresh(job)

    return job


def get_analysis_job(
    db: Session,
    job_id: int,
) -> AnalysisJob | None:

    return db.get(AnalysisJob, job_id)


def list_analysis_jobs(
    db: Session,
    limit: int = 20,
    offset: int = 0,
) -> list[AnalysisJob]:

    statement = (
        select(AnalysisJob)
        .order_by(AnalysisJob.id.desc())
        .offset(offset)
        .limit(limit)
    )

    return list(db.scalars(statement).all())