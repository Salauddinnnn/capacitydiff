from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field

from engine.repository.config import BenchmarkConfig


class InfrastructureConfig(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
    )

    expected_rps: float = Field(gt=0)
    hourly_replica_cost: float = Field(ge=0)
    utilization: float = Field(gt=0, le=1)


class LoadedConfig(BaseModel):

    benchmark: BenchmarkConfig
    infrastructure: InfrastructureConfig


class ConfigurationError(ValueError):
    pass


def load_config(config_path: str | Path) -> LoadedConfig:

    path = Path(config_path)

    if not path.is_file():
        raise ConfigurationError(
            f"Configuration file not found: {path}"
        )

    try:
        with path.open("r", encoding="utf-8") as file:
            data = yaml.safe_load(file)

        if not isinstance(data, dict):
            raise ConfigurationError(
                "Configuration must be a YAML mapping"
            )

        if type(data.get("version")) is not int or data["version"] != 1:
            raise ConfigurationError(
                "Unsupported configuration version"
            )

        repository = data.get("repository")

        if not isinstance(repository, dict):
            raise ConfigurationError("Missing or invalid repository section")

        source = repository.get("source", "remote")

        if source == "remote":
            repository_mapping = {
                "source": "source",
                "url": "repository_url",
                "baseline_branch": "baseline_branch",
                "candidate_branch": "candidate_branch",
            }
        elif source == "local":
            repository_mapping = {
                "source": "source",
                "path": "local_repository_path",
                "baseline_ref": "baseline_branch",
                "candidate_ref": "candidate_branch",
            }
        else:
            raise ConfigurationError("Unsupported repository source")

        sections = {
            "repository": repository_mapping,
            "application": {
                "dockerfile": "dockerfile",
                "port": "application_port",
                "health_endpoint": "health_endpoint",
            },
            "benchmark": {
                "endpoint": "benchmark_endpoint",
                "http_method": "http_method",
                "expected_status_code": "expected_status_code",
                "virtual_users": "virtual_users",
                "duration_seconds": "duration_seconds",
                "warmup_seconds": "warmup_seconds",
                "repetitions": "repetitions",
                "startup_timeout_seconds": "startup_timeout_seconds",
            },
            "resources": {
                "cpu_limit": "cpu_limit",
                "memory_limit_mb": "memory_limit_mb",
            },
            "thresholds": {
                "p95_latency_ms": "p95_threshold_ms",
                "failure_rate_percent": "failure_rate_threshold",
            },
        }

        allowed_sections = {
            "version",
            "infrastructure",
            *sections,
        }

        unknown = set(data) - allowed_sections

        if unknown:
            raise ConfigurationError(
                f"Unknown configuration sections: {unknown}"
            )

        benchmark_data = {}

        for section, mapping in sections.items():

            values = data.get(section)

            if not isinstance(values, dict):
                raise ConfigurationError(
                    f"Missing or invalid section: {section}"
                )

            unknown_fields = set(values) - set(mapping)

            if unknown_fields:
                raise ConfigurationError(
                    f"Unknown fields in {section}: {unknown_fields}"
                )

            for source, destination in mapping.items():
                if source in values:
                    benchmark_data[destination] = values[source]

        benchmark = BenchmarkConfig.model_validate(
            benchmark_data
        )

        infrastructure = InfrastructureConfig.model_validate(
            data.get("infrastructure")
        )

        return LoadedConfig(
            benchmark=benchmark,
            infrastructure=infrastructure,
        )

    except ConfigurationError:
        raise

    except (yaml.YAMLError, ValueError, OSError) as exc:
        raise ConfigurationError(
            f"Invalid configuration: {exc}"
        ) from exc
