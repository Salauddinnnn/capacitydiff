from pydantic import BaseModel, Field, ConfigDict

from engine.optimizer.config import ResourceProfile


class ResourcePricing(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False
    )

    cpu_hourly_rate: float = Field(ge=0)
    memory_gib_hourly_rate: float = Field(ge=0)
    fixed_hourly_cost: float = Field(default=0, ge=0)
    monthly_hours: int = Field(default=730, gt=0)


def estimate_profile_cost(
    profile: ResourceProfile,
    pricing: ResourcePricing
) -> dict:

    cpu_cost = profile.cpu_limit * pricing.cpu_hourly_rate

    memory_cost = (
        profile.memory_limit_mb / 1024
    ) * pricing.memory_gib_hourly_rate

    hourly_cost = (
        cpu_cost
        + memory_cost
        + pricing.fixed_hourly_cost
    )

    return {
        "cpu_limit": profile.cpu_limit,
        "memory_limit_mb": profile.memory_limit_mb,
        "hourly_cost_usd": round(hourly_cost, 8),
        "monthly_cost_usd": round(
            hourly_cost * pricing.monthly_hours, 2
        ),
        "annual_cost_usd": round(
            hourly_cost * pricing.monthly_hours * 12, 2
        ),
        "pricing_source": "user_provided",
        "estimation_type": "projected"
    }
