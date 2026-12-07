import math


def investigate_regression(regression_report: dict) -> dict:
    comparisons = regression_report.get(
        "performance_analysis", {}
    ).get("comparisons", {})

    findings = []

    rules = {
        "cpu_per_request": (
            "CPU efficiency regression",
            "Increased computation per successful request",
            "Investigate expensive loops, algorithms and repeated calculations."
        ),
        "memory_per_request": (
            "Memory efficiency regression",
            "Increased memory consumption per successful request",
            "Investigate allocations, caching and object retention."
        ),
        "p95_latency_ms": (
            "Latency regression",
            "Increased request processing or waiting time",
            "Investigate slow functions, database queries and external calls."
        ),
        "throughput": (
            "Throughput regression",
            "Reduced request processing efficiency",
            "Investigate resource saturation and blocking operations."
        )
    }

    for metric, rule in rules.items():
        comparison = comparisons.get(metric, {})

        if comparison.get("verdict") != "FAIL":
            continue

        change = comparison.get("change_percent")

        if not isinstance(change, (int, float)):
            continue

        if not math.isfinite(change):
            continue

        title, hypothesis, recommendation = rule

        findings.append({
            "metric": metric,
            "title": title,
            "suspected_cause": hypothesis,
            "confidence": "moderate",
            "evidence": {
                "baseline": comparison.get("baseline"),
                "candidate": comparison.get("candidate"),
                "change_percent": change,
                "threshold_percent": comparison.get(
                    "threshold_percent"
                )
            },
            "recommendation": recommendation
        })

    return {
        "investigation_type": "rule_based",
        "status": (
            "findings_available"
            if findings else "no_findings"
        ),
        "total_findings": len(findings),
        "findings": findings,
        "limitations": [
            "Findings are hypotheses, not confirmed root causes.",
            "Function-level profiling is not performed."
        ]
    }
