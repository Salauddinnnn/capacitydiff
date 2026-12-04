from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.benchmark_run import BenchmarkRun


def create_benchmark_run(
    db: Session,
    job_id: int,
    result: dict,
) -> BenchmarkRun:

    benchmark = BenchmarkRun(
        job_id=job_id,
        benchmark_id=result["benchmark_id"],
        target=result["target"],
        virtual_users=result["virtual_users"],
        metrics=result,
    )

    db.add(benchmark)
    db.flush()

    return benchmark


def list_benchmark_runs(
    db: Session,
    job_id: int,
) -> list[BenchmarkRun]:

    statement = (
        select(BenchmarkRun)
        .where(BenchmarkRun.job_id == job_id)
        .order_by(BenchmarkRun.id)
    )

    return list(db.scalars(statement).all())