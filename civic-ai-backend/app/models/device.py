
from datetime import datetime, timezone

from sqlalchemy import (
    DateTime,
    Enum,
    Float,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import DeviceStatus, ValveStatus


class Device(Base):
    __tablename__ = "devices"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    device_code: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False, index=True
    )

    device_name: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    location: Mapped[str] = mapped_column(
        String(500), nullable=False
    )

    latitude: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )

    longitude: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )

    status: Mapped[DeviceStatus] = mapped_column(
        Enum(DeviceStatus, name="device_status"),
        default=DeviceStatus.OFFLINE,
        nullable=False
    )

    valve_status: Mapped[ValveStatus] = mapped_column(
        Enum(ValveStatus, name="valve_status"),
        default=ValveStatus.UNKNOWN,
        nullable=False
    )

    api_key_hash: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )

    installed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    last_seen_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    sensor_readings = relationship(
        "SensorReading", back_populates="device"
    )

    leakage_alerts = relationship(
        "LeakageAlert", back_populates="device"
    )

    control_commands = relationship(
        "ControlCommand", back_populates="device"
    )

    status_logs = relationship(
        "DeviceStatusLog", back_populates="device"
    )
