from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    BackgroundTasks,
)
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.schemas.analysis_job import (
    AnalysisJobCreate,
    AnalysisJobResponse,
)
from backend.app.services.analysis_job_service import (
    create_analysis_job,
    get_analysis_job,
    list_analysis_jobs,
)
from backend.app.services.execution_manager import (
    reserve_execution,
    release_execution,
    run_analysis_in_background,
)


router = APIRouter(
    prefix="/jobs",
    tags=["Analysis Jobs"],
)


@router.post(
    "",
    response_model=AnalysisJobResponse,
    status_code=201,
)
def create_job(
    data: AnalysisJobCreate,
    db: Session = Depends(get_db),
):
    return create_analysis_job(db, data)


@router.get(
    "",
    response_model=list[AnalysisJobResponse],
)
def list_jobs(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    return list_analysis_jobs(db, limit, offset)


@router.get(
    "/{job_id}",
    response_model=AnalysisJobResponse,
)
def get_job(
    job_id: int,
    db: Session = Depends(get_db),
):

    job = get_analysis_job(db, job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Analysis job not found",
        )

    return job


@router.post(
    "/{job_id}/start",
    status_code=202,
)
def start_analysis(
    job_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):

    job = get_analysis_job(db, job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Analysis job not found",
        )

    if job.status != "pending":
        raise HTTPException(
            status_code=409,
            detail="Only pending jobs can be started",
        )

    lock_connection = reserve_execution()

    if lock_connection is None:
        raise HTTPException(
            status_code=409,
            detail="Another analysis is already running",
        )

    try:
        background_tasks.add_task(
            run_analysis_in_background,
            job_id,
            lock_connection,
        )
    except Exception:
        release_execution(lock_connection)
        raise

    return {
        "job_id": job_id,
        "message": "Analysis accepted for execution",
    }