from unittest.mock import patch

from engine.optimizer.config import OptimizationConfig
from engine.optimizer.pricing import ResourcePricing
from engine.optimizer.orchestrator import ResourceOptimizer
from engine.repository.config import BenchmarkConfig


def test_optimizer_execution():

    benchmark = BenchmarkConfig(
        repository_url="https://github.com/example/demo",
        baseline_branch="main",
        candidate_branch="candidate"
    )

    optimization = OptimizationConfig(
        cpu_options=[0.5, 1.0],
        memory_options_mb=[256]
    )

    pricing = ResourcePricing(
        cpu_hourly_rate=0.04,
        memory_gib_hourly_rate=0.005
    )

    optimizer = ResourceOptimizer(
        benchmark,
        optimization,
        pricing
    )

    runtime = {
        "host_port": 32768,
        "base_url": "http://127.0.0.1:32768",
        "container_id": "test-container"
    }

    results = [
        {
            "benchmark_id": f"run-{i}",
            "p95_latency_ms": 80,
            "successful_throughput_rps": 20,
            "failure_rate_percent": 0
        }
        for i in range(6)
    ]

    module = "engine.optimizer.orchestrator"

    with (
        patch(
            f"{module}.start_container",
            return_value=runtime
        ) as start,
        patch(
            f"{module}.wait_for_application"
        ),
        patch(
            f"{module}.run_benchmark",
            side_effect=results
        ) as benchmark_run,
        patch(
            f"{module}.remove_container"
        ) as cleanup
    ):

        report = optimizer.execute(
            image_tag="test-image",
            expected_rps=1000
        )

        assert report["total_profiles"] == 2
        assert report["eligible_profiles"] == 2

        assert (
            report["recommended_profile"]["cpu_limit"]
            == 0.5
        )

        assert start.call_count == 6
        assert benchmark_run.call_count == 6
        assert cleanup.call_count == 6
