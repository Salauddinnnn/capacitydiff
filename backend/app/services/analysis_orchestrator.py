from datetime import datetime, timezone

from sqlalchemy import update

from backend.app.db.session import SessionLocal
from backend.app.models.analysis_job import AnalysisJob

from backend.app.services.benchmark_run_service import (
    create_benchmark_run,
)
from backend.app.services.impact_report_service import (
    create_impact_report,
)

from engine.loadtest.runner import run_benchmark
from engine.analyzer.capacity import detect_capacity
from engine.analyzer.regression import generate_regression_report
from engine.analyzer.report import generate_impact_report


from engine.repository.config import BenchmarkConfig
from engine.repository.orchestrator import RepositoryOrchestrator


def execute_analysis(job_id: int):

    with SessionLocal() as db:

        statement = (
            update(AnalysisJob)
            .where(
                AnalysisJob.id == job_id,
                AnalysisJob.status == "pending",
            )
            .values(
                status="running",
                started_at=datetime.now(timezone.utc),
            )
        )

        result = db.execute(statement)

        if result.rowcount != 1:
            db.rollback()
            return

        db.commit()

        try:
            job = db.get(AnalysisJob, job_id)

            expected_rps = job.expected_rps
            hourly_cost = job.hourly_replica_cost

            analysis_type = job.analysis_type
            repository_config = job.repository_config

            db.commit()

            if analysis_type == "repository":

                from backend.app.schemas.analysis_job import (
                    RepositoryAnalysisConfig
                )

                repository_settings = (
                    RepositoryAnalysisConfig.model_validate(
                        repository_config
                    )
                )

                optimization_request = (
                    repository_settings.optimization
                )

                config = BenchmarkConfig.model_validate(
                    repository_settings.model_dump(
                        exclude={"optimization"}
                    )
                )

                orchestrator = RepositoryOrchestrator(config)

                repository_result = orchestrator.execute(
                    expected_rps=expected_rps,
                    hourly_replica_cost=hourly_cost,
                    optimization_request=optimization_request,
                )

                baseline_reports = repository_result[
                    "benchmark_results"
                ]["baseline"]

                candidate_reports = repository_result[
                    "benchmark_results"
                ]["candidate"]

                baseline_capacity = repository_result[
                    "capacity_results"
                ]["baseline"]

                candidate_capacity = repository_result[
                    "capacity_results"
                ]["candidate"]

                impact_report = repository_result["impact_report"]

                impact_report["repository"] = repository_result[
                    "repository"
                ]

                impact_report["cleanup"] = orchestrator.cleanup_report

            elif analysis_type == "demo":

                baseline_reports = []
                candidate_reports = []

                # Repeated performance benchmarks
                for _ in range(3):

                    baseline = run_benchmark(
                        target="baseline",
                        users=50,
                        duration="30s",
                    )

                    candidate = run_benchmark(
                        target="candidate",
                        users=50,
                        duration="30s",
                    )

                    baseline_reports.append(baseline)
                    candidate_reports.append(candidate)

                # Adaptive capacity detection
                baseline_capacity = detect_capacity(
                    target="baseline",
                    start_users=10,
                    max_users=400,
                    resolution=5,
                    duration="30s",
                )

                candidate_capacity = detect_capacity(
                    target="candidate",
                    start_users=10,
                    max_users=200,
                    resolution=5,
                    duration="30s",
                )

                # Regression analysis
                regression_report = generate_regression_report(
                    baseline_reports,
                    candidate_reports,
                    baseline_capacity,
                    candidate_capacity,
                )

                # Infrastructure impact analysis
                impact_report = generate_impact_report(
                    regression_report,
                    expected_rps,
                    hourly_cost,
                )

            else:
                raise ValueError(
                    f"Unsupported analysis type: {analysis_type}"
                )

            # Save all benchmark results
            all_benchmarks = (
                baseline_reports
                + candidate_reports
                + baseline_capacity["benchmark_history"]
                + candidate_capacity["benchmark_history"]
            )

            for benchmark in all_benchmarks:
                create_benchmark_run(
                    db,
                    job_id,
                    benchmark,
                )

            create_impact_report(
                db,
                job_id,
                impact_report,
            )

            job = db.get(AnalysisJob, job_id)

            job.status = "completed"
            job.completed_at = datetime.now(timezone.utc)

            db.commit()

        except Exception as exc:

            db.rollback()

            job = db.get(AnalysisJob, job_id)

            job.status = "failed"
            job.error_message = str(exc)
            job.completed_at = datetime.now(timezone.utc)

            db.commit()

            raise