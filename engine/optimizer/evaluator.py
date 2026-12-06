import math
from statistics import median

from engine.optimizer.config import OptimizationConfig


def evaluate_profile(
    benchmark_results: list[dict],
    config: OptimizationConfig
) -> dict:

    if len(benchmark_results) != config.repetitions:
        raise ValueError("Incomplete benchmark repetitions")

    benchmark_ids = {
        result["benchmark_id"]
        for result in benchmark_results
    }

    if len(benchmark_ids) != config.repetitions:
        raise ValueError("Duplicate benchmark results")

    latency = []
    throughput = []
    failure_rates = []
    reasons = []

    for index, result in enumerate(benchmark_results, 1):

        p95 = float(result["p95_latency_ms"])
        rps = float(result["successful_throughput_rps"])
        failure = float(result["failure_rate_percent"])

        if not all(
            math.isfinite(value) and value >= 0
            for value in [p95, rps, failure]
        ):
            raise ValueError("Invalid benchmark metrics")

        if failure > 100:
            raise ValueError("Invalid failure rate")

        latency.append(p95)
        throughput.append(rps)
        failure_rates.append(failure)

        if p95 >= config.p95_threshold_ms:
            reasons.append(
                f"Run {index}: latency threshold exceeded"
            )

        if failure >= config.failure_rate_threshold:
            reasons.append(
                f"Run {index}: failure threshold exceeded"
            )

        if rps < config.minimum_throughput_rps:
            reasons.append(
                f"Run {index}: insufficient throughput"
            )

    return {
        "verdict": "FAIL" if reasons else "PASS",
        "eligible": not reasons,
        "repetitions": len(benchmark_results),
        "median_p95_latency_ms": median(latency),
        "median_successful_throughput_rps": median(throughput),
        "median_failure_rate_percent": median(failure_rates),
        "minimum_observed_throughput_rps": min(throughput),
        "maximum_observed_p95_ms": max(latency),
        "rejection_reasons": reasons
    }
