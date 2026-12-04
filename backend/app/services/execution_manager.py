import logging

from sqlalchemy import create_engine, text
from sqlalchemy.pool import NullPool

from backend.app.db.session import engine
from backend.app.services.analysis_orchestrator import (
    execute_analysis,
)


logger = logging.getLogger(__name__)

EXECUTION_LOCK_ID = 20261204

lock_engine = create_engine(
    engine.url,
    poolclass=NullPool,
    isolation_level="AUTOCOMMIT",
)


def reserve_execution():
    connection = lock_engine.connect()

    try:
        acquired = connection.execute(
            text("SELECT pg_try_advisory_lock(:lock_id)"),
            {"lock_id": EXECUTION_LOCK_ID},
        ).scalar()

        if not acquired:
            connection.close()
            return None

        return connection

    except Exception:
        connection.close()
        raise


def release_execution(connection):
    try:
        released = connection.execute(
            text("SELECT pg_advisory_unlock(:lock_id)"),
            {"lock_id": EXECUTION_LOCK_ID},
        ).scalar()

        if not released:
            logger.warning("Execution lock was not held")

    except Exception:
        logger.exception("Failed to release execution lock")

    finally:
        connection.close()


def run_analysis_in_background(job_id: int, connection):
    try:
        execute_analysis(job_id)

    except Exception:
        logger.exception(
            "Analysis job %s failed",
            job_id,
        )

    finally:
        release_execution(connection)
