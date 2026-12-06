from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict



from typing import Literal
from pydantic import model_validator
from engine.repository.config import BenchmarkConfig

from engine.optimizer.request import OptimizationRequest


class RepositoryAnalysisConfig(BenchmarkConfig):

    optimization: OptimizationRequest | None = None

    @model_validator(mode="after")
    def validate_remote_source(self):
        if self.source != "remote":
            raise ValueError(
                "Backend supports remote repositories only"
            )
        return self


class AnalysisJobCreate(BaseModel):

    analysis_type: Literal["demo", "repository"] = "demo"
    repository_config: RepositoryAnalysisConfig | None = None

    @model_validator(mode="after")
    def validate_analysis_type(self):
        if self.analysis_type == "repository" and self.repository_config is None:
            raise ValueError("Repository configuration is required")

        if self.analysis_type == "demo" and self.repository_config is not None:
            raise ValueError("Demo analysis cannot include repository configuration")

        return self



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

    analysis_type: Literal["demo", "repository"] = "demo"
    repository_config: RepositoryAnalysisConfig | None = None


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