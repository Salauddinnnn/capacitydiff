from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.schemas.impact_report import ImpactReportResponse
from backend.app.services.impact_report_service import get_impact_report


router = APIRouter(
    prefix="/jobs",
    tags=["Impact Reports"],
)


@router.get(
    "/{job_id}/report",
    response_model=ImpactReportResponse,
)
def get_report(
    job_id: int,
    db: Session = Depends(get_db),
):

    report = get_impact_report(db, job_id)

    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Impact report not available",
        )

    return report