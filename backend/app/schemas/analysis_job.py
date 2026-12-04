from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class AnalysisJobCreate(BaseModel):

    name: str = Field(min_length=1, max_length=255)

    expected_rps: float = Field(
        gt=0,
        allow_inf_nan=False,
    )

    hourly_replica_cost: float = Field(
        ge=0,
        allow_inf_nan=False,
    )


class AnalysisJobResponse(BaseModel):

    id: int
    name: str
    status: str
    expected_rps: float
    hourly_replica_cost: float
    error_message: str | None
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None

    model_config = ConfigDict(from_attributes=True)