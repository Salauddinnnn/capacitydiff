import argparse
import csv
import json
import os
import subprocess
import math
import re

from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from engine.profiler.docker_profiler import DockerProfiler
from engine.profiler.metrics import (
    calculate_resource_metrics,
    align_resource_samples,
)


ROOT_DIR = Path(__file__).resolve().parents[2]

RESULTS_DIR = ROOT_DIR / "benchmarks" / "results"

IMAGE = "capacitydiff-loadtest:0.1"

TARGETS = {
    "baseline": "http://127.0.0.1:8001",
    "candidate": "http://127.0.0.1:8002",
}

CONTAINERS = {
    "baseline": "capacitydiff-baseline",
    "candidate": "capacitydiff-candidate",
}


def run_benchmark(
    target,
    users=50,
    duration="30s",
    *,
    base_url=None,
    container_id=None,
    endpoint="/calculate",
    expected_status_code=200,
    validate_demo_response=True,
    warmup_seconds=10,
    p95_threshold_ms=200.0,
    failure_rate_threshold_percent=1.0,
):

    if target not in TARGETS:
        raise ValueError("Invalid benchmark target")

    if not 1 <= users <= 400:
        raise ValueError("Users must be between 1 and 400")

    if not re.fullmatch(r"[1-9][0-9]*s", duration):
        raise ValueError("Invalid benchmark duration")

    measurement_seconds = int(duration.removesuffix("s"))

    if not 1 <= measurement_seconds <= 300:
        raise ValueError("Invalid measurement duration")

    if not 5 <= warmup_seconds <= 60:
        raise ValueError("Invalid warmup duration")

    if not 0 < p95_threshold_ms <= 10000:
        raise ValueError("Invalid latency threshold")

    if not 0 < failure_rate_threshold_percent <= 100:
        raise ValueError("Invalid failure threshold")

    if not 200 <= expected_status_code <= 299:
        raise ValueError("Invalid expected status code")

    if (
        not endpoint.startswith("/")
        or endpoint.startswith("//")
        or "\\" in endpoint
        or "#" in endpoint
        or any(
            c.isspace() or ord(c) < 32
            for c in endpoint
        )
    ):
        raise ValueError("Invalid benchmark endpoint")

    target_url = base_url or TARGETS[target]

    target_container = (
        container_id or CONTAINERS[target]
    )

    parsed_url = urlsplit(target_url)

    if (
        parsed_url.scheme != "http"
        or parsed_url.hostname != "127.0.0.1"
        or parsed_url.username is not None
        or parsed_url.password is not None
        or parsed_url.port is None
        or parsed_url.path not in ("", "/")
        or parsed_url.query
        or parsed_url.fragment
    ):
        raise ValueError(
            "Only local benchmark URLs are supported"
        )

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    benchmark_id = (
        f"{target}_{users}users_{timestamp}"
    )

    loadtest_container = (
        f"capacitydiff-loadtest-{uuid4().hex[:12]}"
    )

    spawn_rate = min(users, 50)

    ramp_up_seconds = math.ceil(
        users / spawn_rate
    )

    total_duration = (
        ramp_up_seconds
        + warmup_seconds
        + measurement_seconds
    )

    command = [
        "docker", "run", "--rm",

        "--name", loadtest_container,

        "--network", "host",

        "--user", f"{os.getuid()}:{os.getgid()}",

        "-e", f"BENCHMARK_ENDPOINT={endpoint}",

        "-e",
        f"EXPECTED_STATUS_CODE={expected_status_code}",

        "-e",
        f"VALIDATE_DEMO_RESPONSE="
        f"{str(validate_demo_response).lower()}",

        "-e", f"WARMUP_SECONDS={warmup_seconds}",

        "-v", f"{RESULTS_DIR}:/results",

        IMAGE,

        "-f", "/app/locustfile.py",

        "--headless",

        "--host", target_url,

        "--users", str(users),

        "--spawn-rate", str(spawn_rate),

        "--run-time", f"{total_duration}s",

        "--stop-timeout", "5",

        "--only-summary",

        "--exit-code-on-error", "10",

        "--csv", f"/results/{benchmark_id}",
    ]

    print(f"\nStarting benchmark: {target}")
    print(f"Target URL: {target_url}")
    print(f"Container: {target_container}")
    print(f"Endpoint: {endpoint}")
    print(f"Virtual users: {users}")
    print(f"Duration: {duration}\n")

    profiler = DockerProfiler(target_container)

    try:

        profiler.start()

        print("Resource monitoring started...")

        try:

            process = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                timeout=total_duration + 90,
            )

        except subprocess.TimeoutExpired as exc:

            try:
                subprocess.run(
                    [
                        "docker",
                        "rm",
                        "-f",
                        loadtest_container,
                    ],
                    capture_output=True,
                    timeout=30,
                )
            except (OSError, subprocess.TimeoutExpired):
                pass

            raise RuntimeError(
                "Benchmark execution timed out"
            ) from exc

        finally:

            resource_samples = profiler.stop()

    finally:

        profiler.client.close()

    print(process.stdout, end="")

    print("Resource monitoring completed.")

    if process.returncode not in (0, 10):
        raise RuntimeError(
            f"Benchmark execution failed: "
            f"{process.returncode}"
        )

    measurement_start = None
    measurement_end = None
    final_stats = None

    for line in process.stdout.splitlines():

        if line.startswith("MEASUREMENT_START="):

            measurement_start = float(
                line.split("=", 1)[1]
            )

        elif line.startswith("MEASUREMENT_END="):

            measurement_end = float(
                line.split("=", 1)[1]
            )

        elif line.startswith("FINAL_STATS="):

            final_stats = json.loads(
                line.split("=", 1)[1]
            )

    if (
        measurement_start is None
        or measurement_end is None
        or measurement_end <= measurement_start
    ):
        raise RuntimeError(
            "Invalid measurement timestamps"
        )

    if final_stats is None:
        raise RuntimeError(
            "Final Locust statistics not found"
        )

    if len(resource_samples) < 2:
        raise RuntimeError(
            "Insufficient resource samples"
        )

    actual_duration = (
        measurement_end - measurement_start
    )

    print("Measurement duration:", actual_duration)

    print(
        "Profiler start:",
        resource_samples[0]["timestamp"],
    )

    print(
        "Profiler end:",
        resource_samples[-1]["timestamp"],
    )

    print("Measurement start:", measurement_start)
    print("Measurement end:", measurement_end)

    stats_file = (
        RESULTS_DIR / f"{benchmark_id}_stats.csv"
    )

    if not stats_file.exists():
        raise RuntimeError(
            "Benchmark statistics not generated"
        )

    with stats_file.open(newline="") as file:

        reader = csv.DictReader(file)

        stats = next(
            (
                row for row in reader
                if row["Name"] == "Aggregated"
            ),
            None,
        )

    if stats is None:
        raise RuntimeError(
            "Aggregated statistics not found"
        )

    total_requests = final_stats["total_requests"]
    failed_requests = final_stats["failed_requests"]

    if total_requests == 0:
        raise RuntimeError("No requests completed")

    successful_requests = (
        total_requests - failed_requests
    )

    aligned_samples = align_resource_samples(
        resource_samples,
        measurement_start,
        measurement_end,
    )

    resource_metrics = calculate_resource_metrics(
        aligned_samples,
        successful_requests=successful_requests,
    )

    failure_rate_percent = (
        failed_requests / total_requests
    ) * 100

    p95 = final_stats["p95_latency_ms"]
    p99 = final_stats["p99_latency_ms"]

    throughput = (
        total_requests / actual_duration
    )

    summary = {

        "measurement_version": "1.0",

        "measurement_duration_seconds": (
            actual_duration
        ),

        "benchmark_id": benchmark_id,

        "target": target,

        "target_url": target_url,

        "container_reference": target_container,

        "benchmark_endpoint": endpoint,

        "expected_status_code": expected_status_code,

        "validate_demo_response": validate_demo_response,

        "virtual_users": users,

        "duration": duration,

        "warmup_seconds": warmup_seconds,

        "total_requests": total_requests,

        "successful_requests": successful_requests,

        "failed_requests": failed_requests,

        "throughput_rps": throughput,

        "successful_throughput_rps": (
            successful_requests / actual_duration
        ),

        "avg_latency_ms": (
            final_stats["avg_latency_ms"]
        ),

        "p95_latency_ms": p95,

        "p99_latency_ms": p99,

        "failure_rate_percent": failure_rate_percent,

        "thresholds": {

            "p95_latency_ms": p95_threshold_ms,

            "failure_rate_percent": (
                failure_rate_threshold_percent
            ),
        },

        "thresholds_passed": (

            p95 < p95_threshold_ms

            and failure_rate_percent
            < failure_rate_threshold_percent

        ),

        "raw_stats_file": str(stats_file),

        "resource_metrics": resource_metrics,
    }

    result_file = (
        RESULTS_DIR / f"{benchmark_id}.json"
    )

    with result_file.open("w") as file:

        json.dump(
            summary,
            file,
            indent=4,
        )

    print("\nCapacityDiff Benchmark Summary")

    print(json.dumps(summary, indent=4))

    return summary


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="CapacityDiff Load Testing Engine"
    )

    parser.add_argument(
        "--target",
        choices=TARGETS.keys(),
        required=True,
    )

    parser.add_argument(
        "--users",
        type=int,
        default=50,
    )

    parser.add_argument(
        "--duration",
        default="30s",
    )

    args = parser.parse_args()

    if args.users <= 0:
        parser.error("--users must be positive")

    run_benchmark(
        target=args.target,
        users=args.users,
        duration=args.duration,
    )
