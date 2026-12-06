from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import AlertSeverity, AlertStatus, LeakageStatus


class LeakageAlertCreate(BaseModel):
    device_id: int
    leakage_status: LeakageStatus
    severity: AlertSeverity = AlertSeverity.MEDIUM
    flow_difference: float = Field(..., ge=0)
    message: str = Field(..., min_length=5)
    location: str | None = None


class LeakageAlertStatusUpdate(BaseModel):
    status: AlertStatus


class LeakageAlertResponse(BaseModel):
    id: int
    device_id: int
    leakage_status: LeakageStatus
    severity: AlertSeverity
    status: AlertStatus
    flow_difference: float
    message: str
    location: str | None
    detected_at: datetime
    resolved_at: datetime | None

    model_config = ConfigDict(from_attributes=True)