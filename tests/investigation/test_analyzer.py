from engine.investigation.analyzer import (
    investigate_regression
)


def test_cpu_regression():
    report = {
        "performance_analysis": {
            "comparisons": {
                "cpu_per_request": {
                    "baseline": 0.002,
                    "candidate": 0.006,
                    "change_percent": 200,
                    "threshold_percent": 15,
                    "verdict": "FAIL"
                }
            }
        }
    }

    result = investigate_regression(report)

    assert result["total_findings"] == 1
    assert result["findings"][0]["metric"] == "cpu_per_request"


def test_healthy_performance():
    report = {
        "performance_analysis": {
            "comparisons": {
                "cpu_per_request": {
                    "verdict": "PASS",
                    "change_percent": 5
                }
            }
        }
    }

    result = investigate_regression(report)

    assert result["total_findings"] == 0


def test_missing_metrics():
    result = investigate_regression({})

    assert result["status"] == "no_findings"


def test_inconclusive_metrics():
    report = {
        "performance_analysis": {
            "comparisons": {
                "cpu_per_request": {
                    "verdict": "INCONCLUSIVE",
                    "change_percent": None
                }
            }
        }
    }

    result = investigate_regression(report)

    assert result["total_findings"] == 0
