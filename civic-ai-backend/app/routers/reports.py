
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.models.enums import (
    UserRole,
    ComplaintStatus,
    AlertStatus,
    AlertSeverity,
    RoadInspectionStatus,
)
from app.models.user import User

from app.schemas.complaint import ComplaintResponse
from app.schemas.leakage_alert import LeakageAlertResponse
from app.schemas.road_inspection_alert import RoadInspectionAlertResponse

from app.services.report_service import (
    get_complaint_report,
    get_leakage_report,
    get_road_inspection_report,
)


router = APIRouter(
    prefix="/api/reports",
    tags=["Reports"],
)


ReportUser = Annotated[
    User,
    Depends(require_roles(UserRole.ADMIN, UserRole.AUTHORITY))
]


@router.get(
    "/complaints",
    response_model=list[ComplaintResponse],
)
def complaint_report(
    db: Annotated[Session, Depends(get_db)],
    current_user: ReportUser,
    status: ComplaintStatus | None = None,
    category: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    assigned_to_id: int | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
):
    return get_complaint_report(
        db=db,
        status=status,
        category=category,
        date_from=date_from,
        date_to=date_to,
        assigned_to_id=assigned_to_id,
        skip=skip,
        limit=limit,
    )


@router.get(
    "/leakage",
    response_model=list[LeakageAlertResponse],
)
def leakage_report(
    db: Annotated[Session, Depends(get_db)],
    current_user: ReportUser,
    status: AlertStatus | None = None,
    severity: AlertSeverity | None = None,
    device_id: int | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
):
    return get_leakage_report(
        db=db,
        status=status,
        severity=severity,
        device_id=device_id,
        date_from=date_from,
        date_to=date_to,
        skip=skip,
        limit=limit,
    )


@router.get(
    "/road-inspection",
    response_model=list[RoadInspectionAlertResponse],
)
def road_inspection_report(
    db: Annotated[Session, Depends(get_db)],
    current_user: ReportUser,
    status: RoadInspectionStatus | None = None,
    severity: AlertSeverity | None = None,
    assigned_to: int | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
):
    return get_road_inspection_report(
        db=db,
        status=status,
        severity=severity,
        assigned_to=assigned_to,
        date_from=date_from,
        date_to=date_to,
        skip=skip,
        limit=limit,
    )
