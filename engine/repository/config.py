from pathlib import PurePosixPath
from typing import Literal

from pydantic import BaseModel, Field, field_validator, ConfigDict

from engine.repository.validator import validate_repository_url


class BenchmarkConfig(BaseModel):

    model_config = ConfigDict(extra="forbid")

    repository_url: str

    baseline_branch: str = Field(min_length=1, max_length=255)
    candidate_branch: str = Field(min_length=1, max_length=255)

    dockerfile: str = "Dockerfile"

    application_port: int = Field(
        default=8000, ge=1, le=65535
    )

    health_endpoint: str = "/health"
    benchmark_endpoint: str = "/"

    http_method: Literal["GET"] = "GET"

    expected_status_code: int = Field(
        default=200, ge=200, le=299
    )

    cpu_limit: float = Field(
        default=1.0, ge=0.25, le=2.0
    )

    memory_limit_mb: int = Field(
        default=256, ge=128, le=1024
    )

    virtual_users: int = Field(
        default=50, ge=1, le=400
    )

    duration_seconds: int = Field(
        default=30, ge=10, le=300
    )

    warmup_seconds: int = Field(
        default=10, ge=5, le=60
    )

    repetitions: int = Field(
        default=3, ge=3, le=5
    )

    p95_threshold_ms: float = Field(
        default=200.0, gt=0, le=10000
    )

    failure_rate_threshold: float = Field(
        default=0.01, gt=0, le=100
    )

    startup_timeout_seconds: int = Field(
        default=60, ge=10, le=300
    )

    @field_validator("repository_url")
    @classmethod
    def validate_url(cls, value: str) -> str:
        return validate_repository_url(value)

    @field_validator("dockerfile")
    @classmethod
    def validate_dockerfile(cls, value: str) -> str:

        path = PurePosixPath(value)

        if (
            not value
            or path.is_absolute()
            or ".." in path.parts
            or "\\" in value
            or any(ord(c) < 32 for c in value)
            or not path.name
        ):
            raise ValueError(
                "Dockerfile must be a valid relative path."
            )

        return str(path)

    @field_validator(
        "health_endpoint",
        "benchmark_endpoint",
    )
    @classmethod
    def validate_endpoint(cls, value: str) -> str:

        if (
            not value.startswith("/")
            or value.startswith("//")
            or "\\" in value
            or "#" in value
            or any(
                c.isspace() or ord(c) < 32
                for c in value
            )
        ):
            raise ValueError(
                "Endpoint must be a relative HTTP path."
            )

        return value