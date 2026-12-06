
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles

from app.models.device import Device
from app.models.enums import UserRole

from app.schemas.control_command import (
    ControlCommandCreate,
    ControlCommandResponse,
)

from app.services.control_service import (
    create_control_command,
    get_device_commands,
)


router = APIRouter(
    prefix="/api/control",
    tags=["Valve Control"],
)


@router.post(
    "/devices/{device_id}/commands",
    response_model=ControlCommandResponse,
    status_code=status.HTTP_201_CREATED,
)
def request_valve_control(
    device_id: int,
    command_data: ControlCommandCreate,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_roles(UserRole.ADMIN, UserRole.AUTHORITY)
    ),
):
    if command_data.device_id != device_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Device ID in URL and request body do not match",
        )

    device = (
        db.query(Device)
        .filter(Device.id == device_id)
        .first()
    )

    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found",
        )

    return create_control_command(
        db=db,
        device=device,
        requested_by_id=current_user.id,
        action=command_data.action,
        reason=command_data.reason,
    )


@router.get(
    "/devices/{device_id}/commands",
    response_model=list[ControlCommandResponse],
)
def read_control_command_history(
    device_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_roles(UserRole.ADMIN, UserRole.AUTHORITY)
    ),
):
    device = (
        db.query(Device)
        .filter(Device.id == device_id)
        .first()
    )

    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found",
        )

    return get_device_commands(db, device_id)
