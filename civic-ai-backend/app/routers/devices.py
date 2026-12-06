from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.models.enums import UserRole
from app.schemas.device import (
    DeviceCreate,
    DeviceResponse,
    DeviceRegistrationResponse,
)
from app.services.device_service import (
    create_device,
    get_all_devices,
    get_device_by_id,
)

router = APIRouter(
    prefix="/api/devices",
    tags=["Devices"],
)


@router.post(
    "/",
    response_model=DeviceRegistrationResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_device(
    device_data: DeviceCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(UserRole.ADMIN)),
):
    try:
        device, device_api_key = create_device(
            db,
            device_data,
        )

        return {
            "device": device,
            "device_api_key": device_api_key,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )


@router.get(
    "/",
    response_model=list[DeviceResponse],
)
def list_devices(
    db: Session = Depends(get_db),
    current_user=Depends(
        require_roles(UserRole.ADMIN, UserRole.AUTHORITY)
    ),
):
    return get_all_devices(db)


@router.get(
    "/{device_id}",
    response_model=DeviceResponse,
)
def device_details(
    device_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_roles(UserRole.ADMIN, UserRole.AUTHORITY)
    ),
):
    device = get_device_by_id(db, device_id)

    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found",
        )

    return device