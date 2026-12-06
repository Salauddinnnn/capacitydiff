from pydantic import BaseModel, Field, ConfigDict


class ResourceProfile(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False
    )

    cpu_limit: float = Field(ge=0.25, le=2.0)
    memory_limit_mb: int = Field(ge=128, le=1024)


class OptimizationConfig(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False
    )

    cpu_options: list[float] = Field(
        default_factory=lambda: [0.25, 0.5, 1.0],
        min_length=1,
        max_length=4
    )

    memory_options_mb: list[int] = Field(
        default_factory=lambda: [128, 256, 512],
        min_length=1,
        max_length=4
    )

    virtual_users: int = Field(default=20, ge=1, le=400)
    duration_seconds: int = Field(default=10, ge=10, le=300)
    warmup_seconds: int = Field(default=5, ge=5, le=60)
    repetitions: int = Field(default=3, ge=3, le=5)

    p95_threshold_ms: float = Field(default=200, gt=0)
    failure_rate_threshold: float = Field(default=1.0, gt=0, le=100)
    minimum_throughput_rps: float = Field(default=15, gt=0)

    def generate_profiles(self) -> list[ResourceProfile]:
        return [
            ResourceProfile(
                cpu_limit=cpu,
                memory_limit_mb=memory
            )
            for cpu in sorted(set(self.cpu_options))
            for memory in sorted(set(self.memory_options_mb))
        ]
