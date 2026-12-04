from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ImpactReportResponse(BaseModel):

    id: int
    job_id: int
    report_id: str
    verdict: str
    report_data: dict
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)