from engine.analyzer.capacity import detect_capacity
from engine.repository.config import BenchmarkConfig
from engine.runtime.container_manager import (
    start_container,
    remove_container
)
from engine.runtime.healthcheck import wait_for_application


def validate_profile_capacity(
    image_tag,
    benchmark_config,
    optimization_config,
    profile
):
    settings = optimization_config

    config = BenchmarkConfig.model_validate({
        **benchmark_config.model_dump(),
        "cpu_limit": profile["cpu_limit"],
        "memory_limit_mb": profile["memory_limit_mb"]
    })

    runtime = start_container(
        image_tag,
        config,
        "candidate"
    )

    try:
        wait_for_application(
            runtime["host_port"],
            config
        )

        result = detect_capacity(
            target="candidate",
            start_users=min(10, settings.virtual_users),
            max_users=400,
            resolution=5,
            duration=f"{settings.duration_seconds}s",
            base_url=runtime["base_url"],
            container_id=runtime["container_id"],
            endpoint=config.benchmark_endpoint,
            expected_status_code=config.expected_status_code,
            validate_demo_response=False,
            warmup_seconds=settings.warmup_seconds,
            p95_threshold_ms=settings.p95_threshold_ms,
            failure_rate_threshold_percent=(
                settings.failure_rate_threshold
            )
        )

        return result

    finally:
        remove_container(runtime["container_id"])
