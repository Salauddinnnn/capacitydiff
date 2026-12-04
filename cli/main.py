import argparse
import json
import sys
from pathlib import Path

from cli.config_loader import (
    load_config,
    ConfigurationError,
)
from engine.repository.orchestrator import (
    RepositoryOrchestrator,
)


EXIT_PASS = 0
EXIT_FAIL = 1
EXIT_INCONCLUSIVE = 2
EXIT_ERROR = 3


def validate_command(args):

    config = load_config(args.config)

    print(config.model_dump_json(indent=2))
    print("\nConfiguration validation: PASSED")

    return EXIT_PASS


def analyze_command(args):

    config = load_config(args.config)

    print("Starting CapacityDiff analysis")
    print("Source:", config.benchmark.source)
    print(
        "Repository:",
        config.benchmark.local_repository_path
        or config.benchmark.repository_url,
    )
    print("Baseline:", config.benchmark.baseline_branch)
    print("Candidate:", config.benchmark.candidate_branch)

    if config.benchmark.source == "local":
        orchestrator = RepositoryOrchestrator(
            config.benchmark,
            local_repository_path=config.benchmark.local_repository_path,
            baseline_ref=config.benchmark.baseline_branch,
            candidate_ref=config.benchmark.candidate_branch,
        )
    else:
        orchestrator = RepositoryOrchestrator(
            config.benchmark
        )

    result = orchestrator.execute(
        expected_rps=config.infrastructure.expected_rps,
        hourly_replica_cost=(
            config.infrastructure.hourly_replica_cost
        ),
        utilization=config.infrastructure.utilization,
    )

    report = result["impact_report"]

    report["repository"] = result["repository"]
    report["cleanup"] = orchestrator.cleanup_report

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    output.write_text(
        json.dumps(report, indent=2, allow_nan=False),
        encoding="utf-8",
    )

    verdict = report["verdict"]

    print("\nCapacityDiff Analysis Completed")
    print("Report ID:", report["report_id"])
    print("Verdict:", verdict)
    print("Report saved:", output.resolve())
    print("Cleanup:", orchestrator.cleanup_report["status"])

    if orchestrator.cleanup_report["status"] != "completed":
        print("Warning: Resource cleanup incomplete")
        return EXIT_ERROR

    return {
        "PASS": EXIT_PASS,
        "FAIL": EXIT_FAIL,
        "INCONCLUSIVE": EXIT_INCONCLUSIVE,
    }.get(verdict, EXIT_ERROR)


def main():

    parser = argparse.ArgumentParser(
        prog="capacitydiff",
        description=(
            "Pre-deployment Infrastructure Intelligence"
        ),
    )

    parser.add_argument(
        "--version",
        action="version",
        version="CapacityDiff 0.1.0",
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True,
    )

    validate = commands.add_parser(
        "validate",
        help="Validate benchmark configuration",
    )

    validate.add_argument(
        "--config",
        required=True,
    )

    validate.set_defaults(handler=validate_command)

    analyze = commands.add_parser(
        "analyze",
        help="Execute repository analysis",
    )

    analyze.add_argument(
        "--config",
        required=True,
    )

    analyze.add_argument(
        "--output",
        default="benchmarks/results/cli-report.json",
    )

    analyze.set_defaults(handler=analyze_command)

    args = parser.parse_args()

    try:
        return args.handler(args)

    except ConfigurationError as exc:
        print(
            f"Configuration error: {exc}",
            file=sys.stderr,
        )
        return EXIT_ERROR

    except Exception as exc:
        print(
            f"Analysis error: {exc}",
            file=sys.stderr,
        )
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
