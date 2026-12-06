
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.models.user import User
from app.models.enums import UserRole, RoadInspectionStatus, AlertSeverity

from app.schemas.road_inspection_alert import (
    RoadInspectionAlertResponse,
    RoadInspectionAssignRequest,
)

from app.services.road_inspection_service import (
    get_road_inspection_alerts,
    get_road_inspection_alert,
    assign_road_inspection,
    resolve_road_inspection,
)


router = APIRouter(
    prefix="/api/road-inspection",
    tags=["Road Inspection"],
)


@router.get(
    "/alerts",
    response_model=list[RoadInspectionAlertResponse],
)
def list_road_inspection_alerts(
    alert_status: RoadInspectionStatus | None = None,
    severity: AlertSeverity | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.AUTHORITY)
    ),
):
    return get_road_inspection_alerts(
        db=db,
        status=alert_status,
        severity=severity,
    )


@router.get(
    "/alerts/{alert_id}",
    response_model=RoadInspectionAlertResponse,
)
def road_inspection_alert_detail(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.AUTHORITY)
    ),
):
    alert = get_road_inspection_alert(db, alert_id)

    if alert is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Road inspection alert not found.",
        )

    return alert


@router.patch(
    "/alerts/{alert_id}/assign",
    response_model=RoadInspectionAlertResponse,
)
def assign_inspection_alert(
    alert_id: int,
    payload: RoadInspectionAssignRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    ),
):
    alert = get_road_inspection_alert(db, alert_id)

    if alert is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Road inspection alert not found.",
        )

    try:
        return assign_road_inspection(
            db=db,
            alert=alert,
            authority_id=payload.assigned_to,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.patch(
    "/alerts/{alert_id}/resolve",
    response_model=RoadInspectionAlertResponse,
)
def resolve_inspection_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.AUTHORITY)
    ),
):
    alert = get_road_inspection_alert(db, alert_id)

    if alert is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Road inspection alert not found.",
        )

    # Only Admin or the assigned Authority can resolve.
    if (
        current_user.role == UserRole.AUTHORITY
        and alert.assigned_to != current_user.id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only resolve inspections assigned to you.",
        )

    try:
        return resolve_road_inspection(db, alert)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )
