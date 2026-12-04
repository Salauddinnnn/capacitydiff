
import argparse
import json

from datetime import datetime, timezone

from engine.loadtest.runner import (
    run_benchmark,
    RESULTS_DIR,
)


def detect_capacity(
    target,
    start_users=10,
    max_users=200,
    resolution=5,
    duration="30s",
):

    if not 0 < start_users <= max_users:
        raise ValueError("Invalid user limits")

    if resolution <= 0:
        raise ValueError("Resolution must be positive")

    history = []

    best_result = None

    lower = 0
    upper = None

    users = start_users

    def evaluate(user_count):

        result = run_benchmark(
            target=target,
            users=user_count,
            duration=duration,
        )

        history.append(result)

        return result

    # Phase 1: Find passing and failing boundaries.

    while True:

        result = evaluate(users)

        if result["thresholds_passed"]:

            lower = users
            best_result = result

            if users == max_users:
                break

            users = min(users * 2, max_users)

        else:

            upper = users
            break

    # Phase 2: Refine boundary using binary search.

    while upper is not None and upper - lower > resolution:

        middle = (lower + upper) // 2

        result = evaluate(middle)

        if result["thresholds_passed"]:

            lower = middle
            best_result = result

        else:

            upper = middle

    if best_result is None:
        status = "no_passing_load_found"

    elif upper is None:
        status = "test_limit_reached"

    else:
        status = "capacity_boundary_estimated"

    report = {
        "target": target,

        "status": status,

        "max_passing_users": lower,

        "first_failing_boundary": upper,

        "observed_capacity_rps": (
            best_result["throughput_rps"]
            if best_result else None
        ),

        "capacity_p95_ms": (
            best_result["p95_latency_ms"]
            if best_result else None
        ),

        "resolution_users": resolution,

        "total_benchmarks": len(history),

        "best_result": best_result,

        "benchmark_history": history,
    }

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    report_path = RESULTS_DIR / (
        f"capacity_{target}_{timestamp}.json"
    )

    with report_path.open("w") as file:
        json.dump(report, file, indent=4)

    print("\nCapacity Detection Summary")

    print(json.dumps({
        "target": target,
        "status": status,
        "max_passing_users": lower,
        "first_failing_boundary": upper,
        "observed_capacity_rps": report[
            "observed_capacity_rps"
        ],
        "total_benchmarks": len(history),
        "report_file": str(report_path),
    }, indent=4))

    return report


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Adaptive Capacity Detection"
    )

    parser.add_argument(
        "--target",
        choices=["baseline", "candidate"],
        required=True,
    )

    parser.add_argument(
        "--start-users", type=int, default=10
    )

    parser.add_argument(
        "--max-users", type=int, default=200
    )

    parser.add_argument(
        "--resolution", type=int, default=5
    )

    parser.add_argument(
        "--duration", default="30s"
    )

    args = parser.parse_args()

    detect_capacity(
        target=args.target,
        start_users=args.start_users,
        max_users=args.max_users,
        resolution=args.resolution,
        duration=args.duration,
    )
