from prometheus_client import REGISTRY
from prometheus_client.core import GaugeMetricFamily
from sqlalchemy import text

from backend.app.db.session import SessionLocal


class AnalysisJobCollector:

    def collect(self):

        jobs = GaugeMetricFamily(
            "capacitydiff_analysis_jobs",
            "Analysis jobs by current database status",
            labels=["status"],
        )

        database_up = GaugeMetricFamily(
            "capacitydiff_database_up",
            "Database metrics collection availability",
        )

        try:
            with SessionLocal() as db:

                rows = db.execute(text("""
                    SELECT status, COUNT(*)
                    FROM analysis_jobs
                    GROUP BY status
                """)).all()

            counts = dict(rows)

            for status in (
                "pending",
                "running",
                "completed",
                "failed",
            ):
                jobs.add_metric(
                    [status],
                    counts.get(status, 0),
                )

            database_up.add_metric([], 1)

            yield jobs

        except Exception:
            database_up.add_metric([], 0)

        yield database_up


REGISTRY.register(AnalysisJobCollector())
