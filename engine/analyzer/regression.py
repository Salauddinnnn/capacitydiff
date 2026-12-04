import argparse
import json
import math
from statistics import median
import sys

from pathlib import Path
from datetime import datetime, timezone


def percentage_change(baseline, candidate):

    if baseline is None or candidate is None:
        return None

    if not math.isfinite(baseline) or not math.isfinite(candidate):
        return None

    if baseline == 0:
        return 0.0 if candidate == 0 else None

    return round(
        ((candidate - baseline) / baseline) * 100,
        2,
    )


def compare_metric(baseline, candidate, lower_is_better=True):

    change = percentage_change(baseline, candidate)

    if change is None:
        status = "inconclusive"

    elif change == 0:
        status = "unchanged"

    elif lower_is_better:
        status = "regressed" if change > 0 else "improved"

    else:
        status = "regressed" if change < 0 else "improved"

    return {
        "baseline": baseline,
        "candidate": candidate,
        "change_percent": change,
        "status": status,
    }
DEFAULT_THRESHOLDS = {
    "capacity_rps": 10.0,
    "throughput_rps": 10.0,
    "p95_latency_ms": 20.0,
    "cpu_per_request": 15.0,
    "memory_per_request": 15.0,
}


def evaluate_metric(
    baseline,
    candidate,
    threshold,
    lower_is_better=True,
):

    result = compare_metric(
        baseline,
        candidate,
        lower_is_better,
    )

    change = result["change_percent"]

    result["threshold_percent"] = threshold

    if change is None:
        result["verdict"] = "INCONCLUSIVE"
        return result

    degradation = change if lower_is_better else -change

    result["verdict"] = (
        "FAIL" if degradation > threshold else "PASS"
    )

    return result
def validate_benchmark_reports(reports, expected_target):

    if len(reports) < 3:
        raise ValueError("At least 3 benchmark reports required")

    benchmark_ids = set()

    for report in reports:

        if report.get("measurement_version") != "1.0":
            raise ValueError("Unsupported measurement version")

        if report.get("target") != expected_target:
            raise ValueError("Incorrect benchmark target")

        benchmark_id = report.get("benchmark_id")

        if not benchmark_id:
            raise ValueError("Missing benchmark ID")

        if benchmark_id in benchmark_ids:
            raise ValueError("Duplicate benchmark report")

        benchmark_ids.add(benchmark_id)

        duration = report.get("measurement_duration_seconds")

        if duration is None or not math.isfinite(duration) or duration <= 0:
            raise ValueError("Invalid measurement duration")
def aggregate_benchmarks(reports):

    if len(reports) < 3:
        raise ValueError("At least 3 benchmark reports required")

    configurations = {
        (r["target"], r["virtual_users"], r["duration"])
        for r in reports
    }

    if len(configurations) != 1:
        raise ValueError("Benchmark configurations must match")

    metrics = {
        "throughput_rps": [],
        "p95_latency_ms": [],
        "cpu_per_request": [],
        "memory_per_request": [],
        "failure_rate_percent": [],
    }

    for report in reports:

        resource = report["resource_metrics"]

        metrics["throughput_rps"].append(
            report["throughput_rps"]
        )

        metrics["p95_latency_ms"].append(
            report["p95_latency_ms"]
        )

        metrics["cpu_per_request"].append(
            resource["cpu_seconds_per_successful_request"]
        )

        metrics["memory_per_request"].append(
            resource["memory_gib_seconds_per_successful_request"]
        )

        metrics["failure_rate_percent"].append(
            report["failure_rate_percent"]
        )

    aggregated = {}

    for name, values in metrics.items():

        if any(v is None or not math.isfinite(v) for v in values):
            aggregated[name] = None
        else:
            aggregated[name] = median(values)

    passed = sum(
        r["thresholds_passed"] for r in reports
    )

    return {
        "target": reports[0]["target"],
        "virtual_users": reports[0]["virtual_users"],
        "duration": reports[0]["duration"],
        "total_runs": len(reports),
        "passed_runs": passed,
        "failed_runs": len(reports) - passed,
        "threshold_consistent": (
            passed == 0 or passed == len(reports)
        ),
        "metrics": aggregated,
    }
def analyze_regression(baseline, candidate):

    if (
        baseline["virtual_users"] != candidate["virtual_users"]
        or baseline["duration"] != candidate["duration"]
    ):
        raise ValueError("Workload configurations must match")

    comparisons = {}

    for metric in [
        "throughput_rps",
        "p95_latency_ms",
        "cpu_per_request",
        "memory_per_request",
    ]:

        comparisons[metric] = evaluate_metric(
            baseline["metrics"][metric],
            candidate["metrics"][metric],
            DEFAULT_THRESHOLDS[metric],
            lower_is_better=(metric != "throughput_rps"),
        )

    reasons = []

    for metric, result in comparisons.items():

        if result["verdict"] == "FAIL":
            reasons.append(f"{metric}: regression detected")

        elif result["verdict"] == "INCONCLUSIVE":
            reasons.append(f"{metric}: insufficient data")

    if (
        not baseline["threshold_consistent"]
        or not candidate["threshold_consistent"]
    ):
        verdict = "INCONCLUSIVE"
        reasons.append("Inconsistent benchmark results")

    elif baseline["failed_runs"] > 0:
        verdict = "INCONCLUSIVE"
        reasons.append("Baseline violates performance thresholds")

    elif candidate["failed_runs"] > 0:
        verdict = "FAIL"
        reasons.append("Candidate violates performance thresholds")

    elif any(
        r["verdict"] == "FAIL"
        for r in comparisons.values()
    ):
        verdict = "FAIL"

    elif any(
        r["verdict"] == "INCONCLUSIVE"
        for r in comparisons.values()
    ):
        verdict = "INCONCLUSIVE"

    else:
        verdict = "PASS"

    return {
        "verdict": verdict,
        "reasons": reasons,
        "comparisons": comparisons,
        "baseline": baseline,
        "candidate": candidate,
    }
def compare_capacity(baseline_capacity, candidate_capacity):

    valid_status = "capacity_boundary_estimated"

    baseline_status = baseline_capacity.get("status")
    candidate_status = candidate_capacity.get("status")

    details = {
        "baseline_status": baseline_status,
        "candidate_status": candidate_status,
        "baseline_observed_rps": baseline_capacity.get(
            "observed_capacity_rps"
        ),
        "candidate_observed_rps": candidate_capacity.get(
            "observed_capacity_rps"
        ),
        "baseline_max_users": baseline_capacity.get(
            "max_passing_users"
        ),
        "candidate_max_users": candidate_capacity.get(
            "max_passing_users"
        ),
        "unit": "requests/second",
    }

    if (
        baseline_status != valid_status
        or candidate_status != valid_status
    ):
        return {
            **details,
            "verdict": "INCONCLUSIVE",
            "reason": "Capacity boundary not established",
            "capacity_comparison_exact": False,
        }

    result = evaluate_metric(
        baseline_capacity["observed_capacity_rps"],
        candidate_capacity["observed_capacity_rps"],
        DEFAULT_THRESHOLDS["capacity_rps"],
        lower_is_better=False,
    )

    result.update(details)
    result["capacity_comparison_exact"] = False
    result["estimation_type"] = "estimated_boundary"

    return result
def generate_regression_report(
    baseline_reports,
    candidate_reports,
    baseline_capacity,
    candidate_capacity,
):
    validate_benchmark_reports(baseline_reports, "baseline")
    validate_benchmark_reports(candidate_reports, "candidate")
    baseline = aggregate_benchmarks(baseline_reports)
    candidate = aggregate_benchmarks(candidate_reports)

    performance = analyze_regression(
        baseline,
        candidate,
    )

    capacity = compare_capacity(
        baseline_capacity,
        candidate_capacity,
    )

    verdicts = [
        performance["verdict"],
        capacity["verdict"],
    ]

    if "INCONCLUSIVE" in verdicts:
        verdict = "INCONCLUSIVE"

    elif "FAIL" in verdicts:
        verdict = "FAIL"

    else:
        verdict = "PASS"

    timestamp = datetime.now(timezone.utc)

    report = {
        "report_id": timestamp.strftime(
            "regression_%Y%m%d_%H%M%S_%f"
        ),
        "created_at": timestamp.isoformat(),
        "verdict": verdict,
        "performance_analysis": performance,
        "capacity_analysis": capacity,
    }

    return report
def save_regression_report(report):

    results_dir = (
        Path(__file__).resolve().parents[2]
        / "benchmarks"
        / "results"
    )

    results_dir.mkdir(parents=True, exist_ok=True)

    report_file = results_dir / (
        report["report_id"] + ".json"
    )

    with report_file.open("w") as file:
        json.dump(report, file, indent=4)

    return report_file
def load_reports(paths):

    return [
        json.loads(Path(path).read_text())
        for path in paths
    ]


def main():

    parser = argparse.ArgumentParser(
        description="CapacityDiff Regression Analyzer"
    )

    parser.add_argument(
        "--baseline",
        nargs="+",
        required=True,
    )

    parser.add_argument(
        "--candidate",
        nargs="+",
        required=True,
    )

    parser.add_argument(
        "--baseline-capacity",
        required=True,
    )

    parser.add_argument(
        "--candidate-capacity",
        required=True,
    )

    args = parser.parse_args()

    report = generate_regression_report(
        baseline_reports=load_reports(args.baseline),
        candidate_reports=load_reports(args.candidate),
        baseline_capacity=json.loads(
            Path(args.baseline_capacity).read_text()
        ),
        candidate_capacity=json.loads(
            Path(args.candidate_capacity).read_text()
        ),
    )

    report_file = save_regression_report(report)

    print("\nCapacityDiff Regression Summary")
    print("Verdict:", report["verdict"])
    print("Performance:", report["performance_analysis"]["verdict"])
    print("Capacity:", report["capacity_analysis"]["verdict"])
    print("Report saved:", report_file)
    exit_codes = {
        "PASS": 0,
        "FAIL": 1,
        "INCONCLUSIVE": 2,
    }

    sys.exit(exit_codes[report["verdict"]])


if __name__ == "__main__":
    main()