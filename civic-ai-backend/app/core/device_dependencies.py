from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import verify_device_api_key
from app.models.device import Device


def get_current_device(
    device_id: int = Header(..., alias="X-Device-ID"),
    device_api_key: str = Header(..., alias="X-Device-API-Key"),
    db: Session = Depends(get_db),
) -> Device:

    device = (
        db.query(Device)
        .filter(Device.id == device_id)
        .first()
    )

    if not device or not device.api_key_hash:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid device credentials",
        )

    if not verify_device_api_key(
        device_api_key,
        device.api_key_hash,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid device credentials",
        )

    return device