from engine.repository.config import BenchmarkConfig
from engine.repository.git_client import prepare_comparison
from engine.runtime.image_builder import build_repository_image
from engine.runtime.container_manager import (
    start_container,
    remove_container,
)
from engine.runtime.healthcheck import wait_for_application
from engine.loadtest.runner import run_benchmark
from engine.analyzer.capacity import detect_capacity


class RepositoryAnalysisError(RuntimeError):
    pass


class RepositoryOrchestrator:

    def __init__(
        self,
        config: BenchmarkConfig,
        *,
        local_repository_path: str | None = None,
        baseline_ref: str | None = None,
        candidate_ref: str | None = None,
    ):
        self.local_repository_path = local_repository_path
        self.baseline_ref = baseline_ref
        self.candidate_ref = candidate_ref


        self.config = config

        self.repository = None
        self.images = {}
        self.containers = {}
        self.health_checks = {}

        self.benchmark_results = {
            "baseline": [],
            "candidate": [],
        }

        self.capacity_results = {}

    def prepare_repository(self):

        print("\nPreparing repository comparison...")

        if self.local_repository_path is not None:

            from engine.repository.local_source import (
                prepare_local_comparison,
            )

            self.repository = prepare_local_comparison(
                repository_path=self.local_repository_path,
                baseline_ref=(
                    self.baseline_ref
                    or self.config.baseline_branch
                ),
                candidate_ref=(
                    self.candidate_ref
                    or self.config.candidate_branch
                ),
            )

        else:

            self.repository = prepare_comparison(
                repository_url=self.config.repository_url,
                baseline_branch=self.config.baseline_branch,
                candidate_branch=self.config.candidate_branch,
            )

        return self.repository

    def build_images(self):

        if self.repository is None:
            raise RepositoryAnalysisError(
                "Repository has not been prepared"
            )

        for target in ("baseline", "candidate"):

            source = self.repository[target]

            print(f"\nBuilding {target} image...")

            self.images[target] = build_repository_image(
                repository_path=source["repository_path"],
                config=self.config,
                target=target,
                commit_sha=source["commit_sha"],
            )

        return self.images

    def start_application(self, target):

        if target in self.containers:
            raise RepositoryAnalysisError(
                f"{target} container already exists"
            )

        image = self.images[target]

        runtime = start_container(
            image_tag=image["image_tag"],
            config=self.config,
            target=target,
        )

        self.containers[target] = runtime

        self.health_checks[target] = wait_for_application(
            host_port=runtime["host_port"],
            config=self.config,
        )

        return runtime

    def stop_application(self, target):

        runtime = self.containers.get(target)

        if runtime is None:
            return

        remove_container(runtime["container_id"])

        del self.containers[target]

    def benchmark_options(self, target):

        runtime = self.containers[target]

        return {
            "base_url": runtime["base_url"],
            "container_id": runtime["container_id"],
            "endpoint": self.config.benchmark_endpoint,
            "expected_status_code": (
                self.config.expected_status_code
            ),
            "validate_demo_response": False,
            "warmup_seconds": self.config.warmup_seconds,
            "p95_threshold_ms": self.config.p95_threshold_ms,
            "failure_rate_threshold_percent": (
                self.config.failure_rate_threshold
            ),
        }

    def benchmark_application(self, target):

        return run_benchmark(
            target=target,
            users=self.config.virtual_users,
            duration=f"{self.config.duration_seconds}s",
            **self.benchmark_options(target),
        )

    def measure_capacity(self, target):

        return detect_capacity(
            target=target,
            start_users=min(10, self.config.virtual_users),
            max_users=400,
            resolution=5,
            duration=f"{self.config.duration_seconds}s",
            **self.benchmark_options(target),
        )

    def execute_benchmarks(self):

        for repetition in range(self.config.repetitions):

            print(
                f"\nBenchmark repetition "
                f"{repetition + 1}/{self.config.repetitions}"
            )

            for target in ("baseline", "candidate"):

                try:

                    self.start_application(target)

                    result = self.benchmark_application(
                        target
                    )

                    self.benchmark_results[target].append(
                        result
                    )

                finally:

                    self.stop_application(target)

        return self.benchmark_results

    def execute_capacity_detection(self):

        for target in ("baseline", "candidate"):

            print(f"\nDetecting {target} capacity...")

            try:

                self.start_application(target)

                self.capacity_results[target] = (
                    self.measure_capacity(target)
                )

            finally:

                self.stop_application(target)

        return self.capacity_results

    def execute(
        self,
        expected_rps,
        hourly_replica_cost,
        utilization=0.7,
        optimization_request=None,
    ):

        try:

            self.prepare_repository()

            self.build_images()

            self.execute_benchmarks()

            self.execute_capacity_detection()

            regression_report = self.generate_regression()

            impact_report = self.generate_impact(
                regression_report=regression_report,
                expected_rps=expected_rps,
                hourly_replica_cost=hourly_replica_cost,
                utilization=utilization,
            )


            from engine.investigation.report import (
                generate_investigation_report
            )

            baseline = self.repository["baseline"]
            candidate = self.repository["candidate"]

            investigation_report = generate_investigation_report(
                regression_report=regression_report,
                repository_path=(
                    self.local_repository_path
                    or baseline["repository_path"]
                ),
                baseline_sha=baseline["commit_sha"],
                candidate_sha=candidate["commit_sha"],
                alternate_repository_path=(
                    None if self.local_repository_path
                    else candidate["repository_path"]
                )
            )

            impact_report["regression_investigation"] = (
                investigation_report
            )

            if optimization_request is not None:

                from engine.optimizer.orchestrator import (
                    ResourceOptimizer
                )

                optimizer = ResourceOptimizer(
                    self.config,
                    optimization_request.settings,
                    optimization_request.pricing,
                )

                optimization_report = (
                    optimizer.execute_with_capacity(
                        image_tag=self.images["candidate"]["image_tag"],
                        expected_rps=expected_rps,
                        utilization=utilization,
                    )
                )

                impact_report["resource_optimization"] = (
                    optimization_report
                )

            return {
                "status": "completed",
                "repository": self.repository,
                "benchmark_results": self.benchmark_results,
                "capacity_results": self.capacity_results,
                "regression_report": regression_report,
                "impact_report": impact_report,
                "verdict": impact_report["verdict"],
            }

        except Exception as exc:

            raise RepositoryAnalysisError(
                f"Repository analysis failed: {exc}"
            ) from exc

        finally:

            self.cleanup()

    def generate_regression(self):

        from engine.analyzer.regression import (
            generate_regression_report,
        )

        return generate_regression_report(
            baseline_reports=self.benchmark_results["baseline"],
            candidate_reports=self.benchmark_results["candidate"],
            baseline_capacity=self.capacity_results["baseline"],
            candidate_capacity=self.capacity_results["candidate"],
        )

    def generate_impact(
        self,
        regression_report,
        expected_rps,
        hourly_replica_cost,
        utilization=0.7,
    ):

        from engine.analyzer.report import (
            generate_impact_report,
        )

        return generate_impact_report(
            regression_report=regression_report,
            expected_rps=expected_rps,
            hourly_replica_cost=hourly_replica_cost,
            utilization=utilization,
        )

    def cleanup(self):

        from engine.runtime.cleanup import cleanup_resources

        containers = [
            runtime["container_id"]
            for runtime in self.containers.values()
        ]

        images = [
            image["image_tag"]
            for image in self.images.values()
        ]

        workspaces = []

        if self.repository:

            for target in ("baseline", "candidate"):

                source = self.repository.get(target)

                if source:
                    workspaces.append(
                        source["workspace_path"]
                    )

        report = cleanup_resources(
            containers=containers,
            images=images,
            workspaces=workspaces,
        )

        self.cleanup_report = report

        print(
            "\nResource cleanup:",
            report["status"],
        )

        for error in report["errors"]:
            print("Cleanup warning:", error)

        return report
