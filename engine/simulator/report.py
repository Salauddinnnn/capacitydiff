from engine.simulator.traffic import simulate_traffic
from engine.simulator.pricing import calculate_scenario_cost


def generate_simulation_report(
    regression_report: dict,
    expected_rps: float,
    hourly_replica_cost: float,
    utilization: float = 0.70,
) -> dict:

    capacity = regression_report.get(
        "capacity_analysis", {}
    )

    baseline_rps = capacity.get(
        "baseline_observed_rps"
    )

    candidate_rps = capacity.get(
        "candidate_observed_rps"
    )

    if (
        capacity.get("verdict") not in ("PASS", "FAIL")
        or not isinstance(baseline_rps, (int, float))
        or not isinstance(candidate_rps, (int, float))
        or baseline_rps <= 0
        or candidate_rps <= 0
    ):
        return {
            "status": "unavailable",
            "reason": "Reliable capacity estimates unavailable",
            "scenarios": []
        }

    baseline = simulate_traffic(
        baseline_rps,
        expected_rps,
        utilization
    )

    candidate = simulate_traffic(
        candidate_rps,
        expected_rps,
        utilization
    )

    scenarios = []

    for old, new in zip(baseline, candidate):

        old_cost = calculate_scenario_cost(
            old["required_replicas"],
            hourly_replica_cost
        )

        new_cost = calculate_scenario_cost(
            new["required_replicas"],
            hourly_replica_cost
        )

        scenarios.append({
            "growth_multiplier": old["growth_multiplier"],
            "expected_rps": old["expected_rps"],

            "baseline_replicas": old["required_replicas"],
            "candidate_replicas": new["required_replicas"],

            "additional_replicas": (
                new["required_replicas"]
                - old["required_replicas"]
            ),

            "baseline_monthly_cost_usd": (
                old_cost["monthly_cost_usd"]
            ),

            "candidate_monthly_cost_usd": (
                new_cost["monthly_cost_usd"]
            ),

            "monthly_cost_difference_usd": round(
                new_cost["monthly_cost_usd"]
                - old_cost["monthly_cost_usd"],
                2
            ),

            "annual_cost_difference_usd": round(
                new_cost["annual_cost_usd"]
                - old_cost["annual_cost_usd"],
                2
            )
        })

    return {
        "status": "completed",
        "simulation_type": "traffic_growth",
        "scenarios": scenarios,
        "assumptions": {
            "target_utilization": utilization,
            "monthly_hours": 730,
            "linear_replica_scaling": True,
            "pricing_source": "user_provided",
            "capacity_basis": "estimated_boundary",
            "production_capacity_verified": False,
            "estimation_type": "projected"
        }
    }
