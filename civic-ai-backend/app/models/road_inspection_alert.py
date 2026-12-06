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
from app.models.enums import RoadInspectionStatus, AlertSeverity


class RoadInspectionAlert(Base):
    __tablename__ = "road_inspection_alerts"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    leakage_alert_id: Mapped[int] = mapped_column(
        ForeignKey("leakage_alerts.id"),
        unique=True,
        nullable=False
    )

    assigned_to: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True
    )

    severity: Mapped[AlertSeverity] = mapped_column(
        Enum(AlertSeverity, name="alert_severity"),
        default=AlertSeverity.MEDIUM,
        nullable=False
    )

    location: Mapped[str] = mapped_column(
        String(500), nullable=False
    )

    description: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    latitude: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )

    longitude: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )

    status: Mapped[RoadInspectionStatus] = mapped_column(
        Enum(
            RoadInspectionStatus,
            name="road_inspection_status"
        ),
        default=RoadInspectionStatus.PENDING_INSPECTION,
        nullable=False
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

    inspected_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    leakage_alert = relationship(
        "LeakageAlert",
        back_populates="road_inspection_alert"
    )

    assigned_authority = relationship(
        "User",
        back_populates="assigned_inspections",
        foreign_keys=[assigned_to]
    )