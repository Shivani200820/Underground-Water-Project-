
from datetime import datetime, timezone

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import ControlAction, CommandStatus


class ControlCommand(Base):
    __tablename__ = "control_commands"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    device_id: Mapped[int] = mapped_column(
        ForeignKey("devices.id"), nullable=False, index=True
    )

    requested_by_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False, index=True
    )

    action: Mapped[ControlAction] = mapped_column(
        Enum(ControlAction, name="control_action"),
        nullable=False
    )

    status: Mapped[CommandStatus] = mapped_column(
        Enum(CommandStatus, name="command_status"),
        default=CommandStatus.PENDING,
        nullable=False
    )

    message: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    requested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    acknowledged_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    device = relationship(
        "Device", back_populates="control_commands"
    )

    requested_by = relationship(
        "User",
        back_populates="control_commands",
        foreign_keys=[requested_by_id]
    )
