from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.device_dependencies import get_current_device
from app.core.dependencies import require_roles

from app.models.device import Device
from app.models.enums import UserRole

from app.schemas.device import DeviceResponse
from app.schemas.sensor_reading import (
    SensorReadingCreate,
    SensorReadingResponse,
)

from app.services.iot_service import (
    save_sensor_reading,
    update_device_heartbeat,
    get_device_readings,
)
from app.schemas.control_command import (
    ControlCommandResponse,
    DeviceCommandResult,
)

from app.services.control_service import (
    get_pending_command,
    get_command_for_device,
    acknowledge_command,
    submit_command_result,
)

router = APIRouter(
    prefix="/api/iot",
    tags=["IoT"],
)


@router.post(
    "/readings",
    response_model=SensorReadingResponse,
    status_code=status.HTTP_201_CREATED,
)
def receive_sensor_reading(
    reading_data: SensorReadingCreate,
    db: Session = Depends(get_db),
    current_device: Device = Depends(get_current_device),
):
    return save_sensor_reading(
        db,
        current_device,
        reading_data,
    )


@router.post(
    "/heartbeat",
    response_model=DeviceResponse,
)
def receive_heartbeat(
    db: Session = Depends(get_db),
    current_device: Device = Depends(get_current_device),
):
    return update_device_heartbeat(
        db,
        current_device,
    )


@router.get(
    "/devices/{device_id}/readings",
    response_model=list[SensorReadingResponse],
)
def read_device_history(
    device_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_roles(UserRole.ADMIN, UserRole.AUTHORITY)
    ),
):
    readings = get_device_readings(db, device_id)

    if not readings:
        # Verify whether the device exists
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

    return readings


@router.get(
    "/commands/pending",
    response_model=ControlCommandResponse | None,
)
def receive_pending_command(
    db: Session = Depends(get_db),
    current_device: Device = Depends(get_current_device),
):
    return get_pending_command(
        db,
        current_device.id,
    )


@router.post(
    "/commands/{command_id}/ack",
    response_model=ControlCommandResponse,
)
def acknowledge_device_command(
    command_id: int,
    db: Session = Depends(get_db),
    current_device: Device = Depends(get_current_device),
):
    command = get_command_for_device(
        db,
        command_id,
        current_device.id,
    )

    return acknowledge_command(
        db,
        command,
    )


@router.post(
    "/commands/{command_id}/result",
    response_model=ControlCommandResponse,
)
def receive_device_command_result(
    command_id: int,
    result_data: DeviceCommandResult,
    db: Session = Depends(get_db),
    current_device: Device = Depends(get_current_device),
):
    command = get_command_for_device(
        db,
        command_id,
        current_device.id,
    )

    return submit_command_result(
        db,
        command,
        current_device,
        result_data.actual_valve_status,
    )
