
from datetime import datetime, timezone

from sqlalchemy import (
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import AlertSeverity, AlertStatus, LeakageStatus


class LeakageAlert(Base):
    __tablename__ = "leakage_alerts"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    device_id: Mapped[int] = mapped_column(
        ForeignKey("devices.id"), nullable=False, index=True
    )

    leakage_status: Mapped[LeakageStatus] = mapped_column(
        Enum(LeakageStatus, name="leakage_status"),
        nullable=False
    )

    severity: Mapped[AlertSeverity] = mapped_column(
        Enum(AlertSeverity, name="alert_severity"),
        default=AlertSeverity.MEDIUM,
        nullable=False
    )

    status: Mapped[AlertStatus] = mapped_column(
        Enum(AlertStatus, name="alert_status"),
        default=AlertStatus.ACTIVE,
        nullable=False
    )

    flow_difference: Mapped[float] = mapped_column(
        Float, nullable=False
    )

    message: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    location: Mapped[str | None] = mapped_column(
        String(500), nullable=True
    )

    detected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    resolved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    device = relationship(
        "Device", back_populates="leakage_alerts"
    )

    road_inspection_alert = relationship(
        "RoadInspectionAlert",
        back_populates="leakage_alert",
        uselist=False
    )
