from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import ComplaintStatus


class ComplaintCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    description: str = Field(..., min_length=10)
    category: str = Field(..., min_length=2, max_length=100)
    address: str = Field(..., min_length=3, max_length=500)

    latitude: float | None = None
    longitude: float | None = None
    image_url: str | None = Field(default=None, max_length=500)


class ComplaintUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=200)
    description: str | None = Field(default=None, min_length=10)
    category: str | None = Field(default=None, min_length=2, max_length=100)
    address: str | None = Field(default=None, min_length=3, max_length=500)


class ComplaintStatusUpdate(BaseModel):
    status: ComplaintStatus


class ComplaintResponse(BaseModel):
    id: int
    title: str
    description: str
    category: str
    address: str
    latitude: float | None
    longitude: float | None
    image_url: str | None
    status: ComplaintStatus
    citizen_id: int
    assigned_to_id: int | None
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None

    model_config = ConfigDict(from_attributes=True)