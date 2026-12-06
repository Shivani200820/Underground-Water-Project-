
from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import DeviceStatus


class DeviceStatusLog(Base):
    __tablename__ = "device_status_logs"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    device_id: Mapped[int] = mapped_column(
        ForeignKey("devices.id"), nullable=False, index=True
    )

    status: Mapped[DeviceStatus] = mapped_column(
        Enum(DeviceStatus, name="device_status"),
        nullable=False
    )

    message: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    device = relationship(
        "Device", back_populates="status_logs"
    )
