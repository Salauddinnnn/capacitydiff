import logging
from threading import Lock

from backend.app.services.analysis_orchestrator import (
    execute_analysis,
)


logger = logging.getLogger(__name__)

execution_lock = Lock()


def reserve_execution() -> bool:

    return execution_lock.acquire(blocking=False)


def release_execution():

    execution_lock.release()


def run_analysis_in_background(job_id: int):

    try:
        execute_analysis(job_id)

    except Exception:
        logger.exception(
            "Analysis job %s failed",
            job_id,
        )

    finally:
        release_execution()