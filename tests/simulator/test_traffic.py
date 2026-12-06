import pytest

from engine.simulator.traffic import simulate_traffic
from engine.simulator.pricing import calculate_scenario_cost
from engine.simulator.report import generate_simulation_report


def test_replica_calculation():

    result = simulate_traffic(
        capacity_rps=100,
        expected_rps=1000
    )

    assert result[0]["required_replicas"] == 15
    assert len(result) == 5


def test_traffic_growth():

    result = simulate_traffic(100, 1000)

    assert result[-1]["expected_rps"] == 10000
    assert result[-1]["required_replicas"] == 143


def test_invalid_capacity():

    with pytest.raises(ValueError):
        simulate_traffic(0, 1000)


def test_invalid_utilization():

    with pytest.raises(ValueError):
        simulate_traffic(100, 1000, 1.5)


def test_cost_calculation():

    result = calculate_scenario_cost(10, 0.05)

    assert result["monthly_cost_usd"] == 365
    assert result["annual_cost_usd"] == 4380


def test_invalid_pricing():

    with pytest.raises(ValueError):
        calculate_scenario_cost(10, -1)


def test_simulation_report():

    report = {
        "capacity_analysis": {
            "verdict": "FAIL",
            "baseline_observed_rps": 100,
            "candidate_observed_rps": 50
        }
    }

    result = generate_simulation_report(
        report, 1000, 0.05
    )

    assert result["status"] == "completed"
    assert len(result["scenarios"]) == 5

    first = result["scenarios"][0]

    assert first["baseline_replicas"] == 15
    assert first["candidate_replicas"] == 29
    assert first["monthly_cost_difference_usd"] == 511


def test_unavailable_capacity():

    result = generate_simulation_report(
        {
            "capacity_analysis": {
                "verdict": "INCONCLUSIVE"
            }
        },
        1000,
        0.05
    )

    assert result["status"] == "unavailable"
    assert result["scenarios"] == []
