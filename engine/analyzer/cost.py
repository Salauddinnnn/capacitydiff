import math
import json
import argparse
from pathlib import Path


def estimate_infrastructure(
    capacity_rps,
    expected_rps,
    hourly_replica_cost,
    utilization=0.70,
    monthly_hours=730,
):

    values = [
        capacity_rps,
        expected_rps,
        hourly_replica_cost,
        utilization,
        monthly_hours,
    ]

    if not all(math.isfinite(v) for v in values):
        raise ValueError("Values must be finite")

    if capacity_rps <= 0 or expected_rps <= 0:
        raise ValueError("Capacity and demand must be positive")

    if hourly_replica_cost < 0 or monthly_hours <= 0:
        raise ValueError("Invalid cost configuration")

    if not 0 < utilization <= 1:
        raise ValueError("Invalid utilization")

    usable_capacity = capacity_rps * utilization

    replicas = math.ceil(
        expected_rps / usable_capacity
    )

    monthly_cost = (
        replicas * hourly_replica_cost * monthly_hours
    )

    return {
        "capacity_per_replica_rps": capacity_rps,
        "usable_capacity_rps": usable_capacity,
        "expected_rps": expected_rps,
        "required_replicas": replicas,
        "hourly_replica_cost_usd": hourly_replica_cost,
        "monthly_cost_usd": round(monthly_cost, 2),
        "target_utilization_percent": utilization * 100,
    }
def compare_infrastructure_cost(
    baseline_capacity,
    candidate_capacity,
    expected_rps,
    hourly_replica_cost,
    utilization=0.70,
    monthly_hours=730,
):

    baseline = estimate_infrastructure(
        baseline_capacity,
        expected_rps,
        hourly_replica_cost,
        utilization,
        monthly_hours,
    )

    candidate = estimate_infrastructure(
        candidate_capacity,
        expected_rps,
        hourly_replica_cost,
        utilization,
        monthly_hours,
    )

    baseline_cost = baseline["monthly_cost_usd"]
    candidate_cost = candidate["monthly_cost_usd"]

    cost_difference = candidate_cost - baseline_cost

    cost_change_percent = (
        round(cost_difference / baseline_cost * 100, 2)
        if baseline_cost > 0 else None
    )

    return {
        "baseline": baseline,
        "candidate": candidate,
        "additional_replicas": (
            candidate["required_replicas"]
            - baseline["required_replicas"]
        ),
        "monthly_cost_difference_usd": round(
            cost_difference, 2
        ),
        "annual_cost_difference_usd": round(
            cost_difference * 12, 2
        ),
        "cost_change_percent": cost_change_percent,
    }
def estimate_cost_from_report(
    report,
    expected_rps,
    hourly_replica_cost,
    utilization=0.70,
    monthly_hours=730,
):

    capacity = report["capacity_analysis"]

    if capacity.get("verdict") not in ("PASS", "FAIL"):
        raise ValueError("Capacity data is inconclusive")

    result = compare_infrastructure_cost(
        baseline_capacity=capacity["baseline"],
        candidate_capacity=capacity["candidate"],
        expected_rps=expected_rps,
        hourly_replica_cost=hourly_replica_cost,
        utilization=utilization,
        monthly_hours=monthly_hours,
    )

    result["source_report_id"] = report["report_id"]
    result["estimation_type"] = "projected"
    result["assumptions"] = {
        "linear_replica_scaling": True,
        "monthly_hours": monthly_hours,
        "pricing_source": "user_provided",
        "capacity_validation": "preliminary",
    }

    return result