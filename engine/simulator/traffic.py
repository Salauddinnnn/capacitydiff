import math


def simulate_traffic(
    capacity_rps: float,
    expected_rps: float,
    utilization: float = 0.70,
    growth_multipliers: tuple = (1, 2, 3, 5, 10),
) -> list[dict]:

    if not math.isfinite(capacity_rps) or capacity_rps <= 0:
        raise ValueError("Capacity must be positive and finite")

    if not math.isfinite(expected_rps) or expected_rps <= 0:
        raise ValueError("Traffic must be positive and finite")

    if not 0 < utilization <= 1:
        raise ValueError("Invalid target utilization")

    effective_capacity = capacity_rps * utilization

    scenarios = []

    for multiplier in growth_multipliers:

        if not math.isfinite(multiplier) or multiplier <= 0:
            raise ValueError("Invalid growth multiplier")

        demand = expected_rps * multiplier

        replicas = math.ceil(
            demand / effective_capacity
        )

        scenarios.append({
            "growth_multiplier": multiplier,
            "expected_rps": demand,
            "capacity_per_replica_rps": capacity_rps,
            "effective_capacity_rps": effective_capacity,
            "required_replicas": replicas,
            "target_utilization": utilization,
            "projected_total_capacity_rps": (
                replicas * effective_capacity
            )
        })

    return scenarios
