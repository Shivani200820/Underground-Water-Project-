from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import DeviceStatus, ValveStatus


class DeviceCreate(BaseModel):
    device_code: str = Field(..., min_length=2, max_length=100)
    device_name: str = Field(..., min_length=2, max_length=150)
    location: str = Field(..., min_length=3, max_length=500)
    latitude: float | None = None
    longitude: float | None = None


class DeviceUpdate(BaseModel):
    device_name: str | None = Field(default=None, min_length=2, max_length=150)
    location: str | None = Field(default=None, min_length=3, max_length=500)
    latitude: float | None = None
    longitude: float | None = None


class DeviceResponse(BaseModel):
    id: int
    device_code: str
    device_name: str
    location: str
    latitude: float | None
    longitude: float | None
    status: DeviceStatus
    valve_status: ValveStatus
    installed_at: datetime | None
    last_seen_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class DeviceRegistrationResponse(BaseModel):
    device: DeviceResponse
    device_api_key: str


class DeviceStatusUpdate(BaseModel):
    status: DeviceStatus
    valve_status: ValveStatus