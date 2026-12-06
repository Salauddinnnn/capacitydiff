import math


def calculate_scenario_cost(
    replicas: int,
    hourly_replica_cost: float,
    monthly_hours: int = 730,
) -> dict:

    if not isinstance(replicas, int) or replicas < 1:
        raise ValueError("Invalid replica count")

    if (
        not math.isfinite(hourly_replica_cost)
        or hourly_replica_cost < 0
    ):
        raise ValueError("Invalid hourly price")

    if monthly_hours <= 0:
        raise ValueError("Invalid monthly hours")

    hourly_cost = replicas * hourly_replica_cost
    monthly_cost = hourly_cost * monthly_hours

    return {
        "hourly_cost_usd": round(hourly_cost, 6),
        "monthly_cost_usd": round(monthly_cost, 2),
        "annual_cost_usd": round(monthly_cost * 12, 2),
        "hourly_replica_cost_usd": hourly_replica_cost,
        "monthly_hours": monthly_hours,
        "pricing_source": "user_provided",
        "estimation_type": "projected"
    }
