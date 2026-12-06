from engine.simulator.report import generate_simulation_report
import json
from pathlib import Path
from datetime import datetime, timezone

from engine.analyzer import capacity
from engine.analyzer.cost import estimate_cost_from_report
from engine.analyzer.recommendations import generate_recommendations


def generate_impact_report(
    regression_report,
    expected_rps,
    hourly_replica_cost,
    utilization=0.70,
):

    capacity = regression_report["capacity_analysis"]

    if capacity.get("verdict") not in ("PASS", "FAIL"):
        cost_report = {
            "estimation_type": "unavailable",
            "reason": "Capacity measurement is inconclusive",
            "additional_replicas": None,
            "monthly_cost_difference_usd": None,
        }
    else:
        cost_report = estimate_cost_from_report(
            regression_report,
            expected_rps,
            hourly_replica_cost,
            utilization,
        )

    recommendations = generate_recommendations(
        regression_report,
        cost_report,
    )

    timestamp = datetime.now(timezone.utc)

    return {
        "report_id": timestamp.strftime(
            "impact_%Y%m%d_%H%M%S_%f"
        ),
        "created_at": timestamp.isoformat(),
        "verdict": regression_report["verdict"],
        "regression_analysis": regression_report,
        "infrastructure_impact": cost_report,
        "recommendations": recommendations,
        "traffic_simulation": generate_simulation_report(
            regression_report=regression_report,
            expected_rps=expected_rps,
            hourly_replica_cost=hourly_replica_cost,
            utilization=utilization,
        ),

    }


def save_impact_report(report):

    results_dir = (
        Path(__file__).resolve().parents[2]
        / "benchmarks"
        / "results"
    )

    results_dir.mkdir(parents=True, exist_ok=True)

    report_file = results_dir / (
        report["report_id"] + ".json"
    )

    report_file.write_text(
        json.dumps(report, indent=4)
    )

    return report_file