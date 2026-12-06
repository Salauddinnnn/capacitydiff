from engine.optimizer.config import OptimizationConfig
from engine.optimizer.pricing import (
    ResourcePricing,
    estimate_profile_cost
)
from engine.optimizer.evaluator import evaluate_profile
from engine.optimizer.recommender import rank_profiles

from engine.repository.config import BenchmarkConfig
from engine.runtime.container_manager import (
    start_container,
    remove_container
)
from engine.runtime.healthcheck import wait_for_application
from engine.loadtest.runner import run_benchmark


class ResourceOptimizer:

    def __init__(
        self,
        benchmark_config: BenchmarkConfig,
        optimization_config: OptimizationConfig,
        pricing: ResourcePricing
    ):
        self.benchmark_config = benchmark_config
        self.optimization_config = optimization_config
        self.pricing = pricing

    def benchmark_profile(self, image_tag, profile):

        settings = self.optimization_config

        config = BenchmarkConfig.model_validate({
            **self.benchmark_config.model_dump(),
            "cpu_limit": profile.cpu_limit,
            "memory_limit_mb": profile.memory_limit_mb,
            "virtual_users": settings.virtual_users,
            "duration_seconds": settings.duration_seconds,
            "warmup_seconds": settings.warmup_seconds,
            "p95_threshold_ms": settings.p95_threshold_ms,
            "failure_rate_threshold":
                settings.failure_rate_threshold
        })

        results = []

        for repetition in range(settings.repetitions):

            print(
                f"Testing CPU={profile.cpu_limit}, "
                f"RAM={profile.memory_limit_mb} MB, "
                f"Run={repetition + 1}/{settings.repetitions}",
                flush=True
            )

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

                result = run_benchmark(
                    target="candidate",
                    users=settings.virtual_users,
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

                results.append(result)

            finally:
                remove_container(runtime["container_id"])

        evaluation = evaluate_profile(
            results,
            settings
        )

        return {
            **profile.model_dump(),
            "evaluation": evaluation,
            "pricing": estimate_profile_cost(
                profile,
                self.pricing
            ),
            "benchmark_results": results
        }

    def execute(
        self,
        image_tag: str,
        expected_rps: float,
        utilization: float = 0.70
    ) -> dict:

        profiles = self.optimization_config.generate_profiles()

        completed = []

        print(
            f"Starting optimization: {len(profiles)} profiles",
            flush=True
        )

        for index, profile in enumerate(profiles, 1):

            print(
                f"Profile {index}/{len(profiles)}",
                flush=True
            )

            result = self.benchmark_profile(
                image_tag,
                profile
            )

            completed.append(result)

        report = rank_profiles(
            completed,
            expected_rps,
            utilization
        )

        report["optimization_type"] = "measured_resource_scan"
        report["image_tag"] = image_tag

        return report


    def execute_with_capacity(
        self,
        image_tag: str,
        expected_rps: float,
        utilization: float = 0.70,
    ) -> dict:

        from engine.optimizer.capacity_validation import (
            validate_profile_capacity
        )
        from engine.optimizer.recommender import (
            rank_capacity_validated_profiles
        )

        preliminary = self.execute(
            image_tag,
            expected_rps,
            utilization,
        )

        profiles = (
            preliminary["ranked_profiles"]
            + preliminary["rejected_profiles"]
        )

        for profile in profiles:
            if not profile["evaluation"]["eligible"]:
                continue

            print(
                f"Validating capacity: "
                f"CPU={profile['cpu_limit']}, "
                f"RAM={profile['memory_limit_mb']} MB",
                flush=True,
            )

            profile["capacity_validation"] = (
                validate_profile_capacity(
                    image_tag,
                    self.benchmark_config,
                    self.optimization_config,
                    profile,
                )
            )

        report = rank_capacity_validated_profiles(
            profiles,
            expected_rps,
            utilization,
        )

        report["optimization_type"] = (
            "capacity_based_resource_scan"
        )
        report["image_tag"] = image_tag

        return report

