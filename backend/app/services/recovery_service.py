import logging
from datetime import datetime, timezone

from sqlalchemy import update

from backend.app.db.session import SessionLocal
from backend.app.models.analysis_job import AnalysisJob
from backend.app.services.execution_manager import (
    reserve_execution,
    release_execution,
)


logger = logging.getLogger(__name__)


def recover_interrupted_jobs() -> int:

    connection = reserve_execution()

    if connection is None:
        logger.info(
            "Recovery skipped: analysis execution lock is held"
        )
        return 0

    try:
        with SessionLocal() as db:

            statement = (
                update(AnalysisJob)
                .where(AnalysisJob.status == "running")
                .values(
                    status="failed",
                    error_message=(
                        "Analysis interrupted before completion"
                    ),
                    completed_at=datetime.now(timezone.utc),
                )
            )

            result = db.execute(statement)
            recovered = result.rowcount

            db.commit()

            logger.info(
                "Recovered %s interrupted analysis jobs",
                recovered,
            )

            return recovered

    finally:
        release_execution(connection)
