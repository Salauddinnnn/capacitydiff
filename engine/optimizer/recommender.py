import math


def rank_profiles(
    profiles: list[dict],
    expected_rps: float,
    utilization: float = 0.70
) -> dict:

    if not math.isfinite(expected_rps) or expected_rps <= 0:
        raise ValueError("Expected traffic must be positive")

    if not math.isfinite(utilization) or not 0 < utilization <= 1:
        raise ValueError("Invalid utilization")

    eligible = []
    rejected = []

    for profile in profiles:

        evaluation = profile["evaluation"]

        if not evaluation["eligible"]:
            rejected.append(profile)
            continue

        observed_rps = evaluation[
            "minimum_observed_throughput_rps"
        ]

        if not math.isfinite(observed_rps) or observed_rps <= 0:
            rejected.append(profile)
            continue

        effective_rps = observed_rps * utilization

        replicas = math.ceil(
            expected_rps / effective_rps
        )

        monthly_cost = (
            replicas
            * profile["pricing"]["monthly_cost_usd"]
        )

        eligible.append({
            **profile,
            "projected_replicas": replicas,
            "projected_monthly_cost_usd": round(
                monthly_cost, 2
            ),
            "projected_annual_cost_usd": round(
                monthly_cost * 12, 2
            )
        })

    eligible.sort(
        key=lambda item: (
            item["projected_monthly_cost_usd"],
            item["evaluation"]["median_p95_latency_ms"]
        )
    )

    return {
        "status": (
            "recommendation_available"
            if eligible
            else "no_eligible_profile"
        ),
        "recommended_profile": (
            eligible[0] if eligible else None
        ),
        "ranked_profiles": eligible,
        "rejected_profiles": rejected,
        "total_profiles": len(profiles),
        "eligible_profiles": len(eligible),
        "assumptions": {
            "expected_rps": expected_rps,
            "utilization": utilization,
            "linear_replica_scaling": True,
            "estimation_type": "projected",
            "throughput_basis": "minimum_observed",
            "capacity_verified": False
        }
    }


def rank_capacity_validated_profiles(
    profiles: list[dict],
    expected_rps: float,
    utilization: float = 0.70
) -> dict:

    prepared = []

    for profile in profiles:

        evaluation = dict(profile["evaluation"])
        capacity = profile.get("capacity_validation", {})

        observed_rps = capacity.get(
            "observed_capacity_rps", 0
        )

        if (
            capacity.get("status")
            != "capacity_boundary_estimated"
            or not isinstance(observed_rps, (int, float))
            or not math.isfinite(observed_rps)
            or observed_rps <= 0
        ):
            evaluation["eligible"] = False

            evaluation["rejection_reasons"] = [
                *evaluation.get("rejection_reasons", []),
                "Capacity boundary not established"
            ]

        else:
            evaluation[
                "minimum_observed_throughput_rps"
            ] = observed_rps

        prepared.append({
            **profile,
            "fixed_load_evaluation": profile["evaluation"],
            "evaluation": evaluation
        })

    report = rank_profiles(
        prepared,
        expected_rps,
        utilization
    )

    report["assumptions"].update({
        "throughput_basis": "estimated_capacity_boundary",
        "capacity_verified": False,
        "capacity_boundary_estimated": True,
        "repeated_capacity_validation": False
    })

    return report
