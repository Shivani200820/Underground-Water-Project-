from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class SensorReadingCreate(BaseModel):

    inlet_flow: float = Field(
        ge=0,
        le=100000
    )

    outlet_flow: float = Field(
        ge=0,
        le=100000
    )

    recorded_at: datetime | None = None


class SensorReadingResponse(BaseModel):

    id: int
    device_id: int
    inlet_flow: float
    outlet_flow: float
    recorded_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )