
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import ControlAction, CommandStatus, ValveStatus


class ControlCommandCreate(BaseModel):
    device_id: int
    action: ControlAction
    reason: str = Field(..., min_length=5, max_length=500)


class DeviceCommandResult(BaseModel):
    actual_valve_status: ValveStatus


class ControlCommandStatusUpdate(BaseModel):
    status: CommandStatus
    message: str | None = None


class ControlCommandResponse(BaseModel):
    id: int
    device_id: int
    requested_by_id: int
    action: ControlAction
    status: CommandStatus
    message: str | None
    requested_at: datetime
    acknowledged_at: datetime | None
    completed_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
