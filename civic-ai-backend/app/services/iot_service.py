
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.device import Device
from app.models.sensor_reading import SensorReading
from app.models.device_status_log import DeviceStatusLog
from app.models.enums import DeviceStatus
from app.schemas.sensor_reading import SensorReadingCreate


def mark_device_online(
    db: Session,
    device: Device
) -> None:

    now = datetime.now(timezone.utc)

    if device.status != DeviceStatus.ONLINE:

        status_log = DeviceStatusLog(
            device_id=device.id,
            status=DeviceStatus.ONLINE,
            message="Device connected successfully."
        )

        db.add(status_log)

    device.status = DeviceStatus.ONLINE
    device.last_seen_at = now


def save_sensor_reading(
    db: Session,
    device: Device,
    reading_data: SensorReadingCreate
) -> SensorReading:

    try:
        # Create sensor reading
        reading = SensorReading(
            device_id=device.id,
            inlet_flow=reading_data.inlet_flow,
            outlet_flow=reading_data.outlet_flow,
            recorded_at=(
                reading_data.recorded_at
                or datetime.now(timezone.utc)
            )
        )

        db.add(reading)

        # Update device status
        mark_device_online(db, device)

        # Save sensor reading first
        db.commit()
        db.refresh(reading)

    except Exception:
        db.rollback()
        raise

    # Run leakage detection after successful reading save
    from app.services.leakage_detection_service import (
        process_sensor_reading
    )

    try:
        process_sensor_reading(
            db=db,
            device=device,
            reading=reading
        )
    except Exception:
        db.rollback()
        raise

    return reading


def update_device_heartbeat(
    db: Session,
    device: Device
) -> Device:

    try:
        mark_device_online(db, device)

        db.commit()
        db.refresh(device)

        return device

    except Exception:
        db.rollback()
        raise


def get_device_readings(
    db: Session,
    device_id: int
) -> list[SensorReading]:

    return (
        db.query(SensorReading)
        .filter(SensorReading.device_id == device_id)
        .order_by(SensorReading.recorded_at.desc())
        .all()
    )
