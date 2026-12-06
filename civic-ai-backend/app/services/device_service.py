import secrets
from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_device_api_key
from app.models.device import Device
from app.models.enums import DeviceStatus, ValveStatus
from app.schemas.device import DeviceCreate


def create_device(
    db: Session,
    device_data: DeviceCreate
) -> tuple[Device, str]:

    # Generate a secure API key
    device_api_key = secrets.token_urlsafe(32)

    # Create device object
    device = Device(
        device_code=device_data.device_code,
        device_name=device_data.device_name,
        location=device_data.location,
        latitude=device_data.latitude,
        longitude=device_data.longitude,
        status=DeviceStatus.OFFLINE,
        valve_status=ValveStatus.UNKNOWN,
        api_key_hash=hash_device_api_key(device_api_key),
        installed_at=datetime.now(timezone.utc),
    )

    try:
        db.add(device)
        db.commit()
        db.refresh(device)

    except IntegrityError:
        db.rollback()
        raise ValueError("Device code already exists.")

    except Exception:
        db.rollback()
        raise

    # Return device and plain API key only once
    return device, device_api_key


def get_all_devices(db: Session) -> list[Device]:
    return (
        db.query(Device)
        .order_by(Device.id.desc())
        .all()
    )


def get_device_by_id(
    db: Session,
    device_id: int
) -> Device | None:

    return (
        db.query(Device)
        .filter(Device.id == device_id)
        .first()
    )