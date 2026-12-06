
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.control_command import ControlCommand
from app.models.device import Device
from app.models.enums import (
    AlertStatus,
    CommandStatus,
    ControlAction,
    DeviceStatus,
    ValveStatus,
)


def get_current_utc_time():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def normalize_datetime(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value

    return value.astimezone(timezone.utc).replace(tzinfo=None)


def validate_device_for_control(device: Device):
    if device.status != DeviceStatus.ONLINE:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Device is offline",
        )

    if not device.last_seen_at:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Device heartbeat not received",
        )

    last_seen = normalize_datetime(device.last_seen_at)
    current_time = get_current_utc_time()

    age_seconds = (current_time - last_seen).total_seconds()

    if age_seconds < 0 or age_seconds > settings.CONTROL_DEVICE_MAX_AGE_SECONDS:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Device heartbeat is stale",
        )


def create_control_command(
    db: Session,
    device: Device,
    requested_by_id: int,
    action: ControlAction,
    reason: str,
):
    validate_device_for_control(device)

    unfinished_command = (
        db.query(ControlCommand)
        .filter(
            ControlCommand.device_id == device.id,
            ControlCommand.status.in_([
                CommandStatus.PENDING,
                CommandStatus.ACKNOWLEDGED,
            ]),
        )
        .first()
    )

    if unfinished_command:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An unfinished command already exists for this device",
        )

    command = ControlCommand(
        device_id=device.id,
        requested_by_id=requested_by_id,
        action=action,
        status=CommandStatus.PENDING,
        message=reason,
        requested_at=get_current_utc_time(),
    )

    db.add(command)
    db.commit()
    db.refresh(command)

    return command


def get_device_commands(
    db: Session,
    device_id: int,
):
    return (
        db.query(ControlCommand)
        .filter(ControlCommand.device_id == device_id)
        .order_by(ControlCommand.requested_at.desc())
        .all()
    )


def get_pending_command(
    db: Session,
    device_id: int,
):
    return (
        db.query(ControlCommand)
        .filter(
            ControlCommand.device_id == device_id,
            ControlCommand.status == CommandStatus.PENDING,
        )
        .order_by(ControlCommand.requested_at.asc())
        .first()
    )


def get_command_for_device(
    db: Session,
    command_id: int,
    device_id: int,
):
    command = (
        db.query(ControlCommand)
        .filter(
            ControlCommand.id == command_id,
            ControlCommand.device_id == device_id,
        )
        .first()
    )

    if not command:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Command not found for this device",
        )

    return command


def acknowledge_command(
    db: Session,
    command: ControlCommand,
):
    if command.status != CommandStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Only pending commands can be acknowledged",
        )

    command.status = CommandStatus.ACKNOWLEDGED
    command.acknowledged_at = get_current_utc_time()

    db.commit()
    db.refresh(command)

    return command


def submit_command_result(
    db: Session,
    command: ControlCommand,
    device: Device,
    actual_valve_status: ValveStatus,
):
    if command.status != CommandStatus.ACKNOWLEDGED:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Command must be acknowledged before submitting its result",
        )

    device.valve_status = actual_valve_status

    expected_status = (
        ValveStatus.OPEN
        if command.action == ControlAction.OPEN
        else ValveStatus.CLOSED
    )

    if actual_valve_status == expected_status:
        command.status = CommandStatus.COMPLETED
        command.message = (
            f"Command completed. Device reported valve status: "
            f"{actual_valve_status.value}"
        )
    else:
        command.status = CommandStatus.FAILED
        command.message = (
            f"Command failed. Expected {expected_status.value}, "
            f"but device reported {actual_valve_status.value}"
        )

    command.completed_at = get_current_utc_time()

    db.commit()
    db.refresh(command)

    return command
