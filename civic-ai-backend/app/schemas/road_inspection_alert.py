
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import (
    RoadInspectionStatus,
    AlertSeverity,
)


class RoadInspectionAssignRequest(BaseModel):
    assigned_to: int = Field(..., gt=0)


class RoadInspectionAlertResponse(BaseModel):
    id: int
    leakage_alert_id: int
    assigned_to: int | None
    severity: AlertSeverity
    location: str
    description: str
    latitude: float | None
    longitude: float | None
    status: RoadInspectionStatus
    created_at: datetime
    updated_at: datetime
    inspected_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
