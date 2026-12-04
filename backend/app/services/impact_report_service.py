from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.impact_report import ImpactReport


def create_impact_report(
    db: Session,
    job_id: int,
    report: dict,
) -> ImpactReport:

    impact_report = ImpactReport(
        job_id=job_id,
        report_id=report["report_id"],
        verdict=report["verdict"],
        report_data=report,
    )

    db.add(impact_report)
    db.flush()

    return impact_report


def get_impact_report(
    db: Session,
    job_id: int,
) -> ImpactReport | None:

    statement = select(ImpactReport).where(
        ImpactReport.job_id == job_id
    )

    return db.scalar(statement)