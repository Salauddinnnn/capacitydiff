from pydantic import BaseModel, ConfigDict, model_validator

from engine.optimizer.config import OptimizationConfig
from engine.optimizer.pricing import ResourcePricing


class OptimizationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    settings: OptimizationConfig
    pricing: ResourcePricing

    @model_validator(mode="after")
    def validate_profiles(self):
        self.settings.generate_profiles()
        return self
