from engine.optimizer.recommender import (
    rank_capacity_validated_profiles
)
from engine.optimizer.orchestrator import ResourceOptimizer


def make_profile(cpu, capacity, status):
    return {
        "cpu_limit": cpu,
        "memory_limit_mb": 256,
        "evaluation": {
            "eligible": True,
            "minimum_observed_throughput_rps": 20,
            "median_p95_latency_ms": 50,
            "rejection_reasons": []
        },
        "pricing": {
            "monthly_cost_usd": cpu * 30
        },
        "capacity_validation": {
            "status": status,
            "observed_capacity_rps": capacity
        }
    }


def test_optimizer_method_exists():
    assert callable(ResourceOptimizer.execute_with_capacity)


def test_capacity_ranking():
    profiles = [
        make_profile(0.5, 40, "capacity_boundary_estimated"),
        make_profile(1.0, 120, "capacity_boundary_estimated")
    ]

    report = rank_capacity_validated_profiles(profiles, 1000)

    assert report["eligible_profiles"] == 2
    assert report["recommended_profile"]["cpu_limit"] == 1.0


def test_unestablished_capacity():
    profiles = [
        make_profile(0.5, 40, "test_limit_reached")
    ]

    report = rank_capacity_validated_profiles(profiles, 1000)

    assert report["recommended_profile"] is None


def test_failed_profile():
    profile = make_profile(
        0.5, 40, "capacity_boundary_estimated"
    )
    profile["evaluation"]["eligible"] = False

    report = rank_capacity_validated_profiles([profile], 1000)

    assert report["eligible_profiles"] == 0
