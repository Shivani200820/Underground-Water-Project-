
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.models.enums import UserRole
from app.models.user import User

from app.schemas.dashboard import (
    DashboardOverview,
    ComplaintStatistics,
    DeviceStatistics,
    LeakageStatistics,
    RoadInspectionStatistics,
)

from app.services.dashboard_service import (
    get_dashboard_overview,
    get_complaint_statistics,
    get_device_statistics,
    get_leakage_statistics,
    get_road_inspection_statistics,
)


router = APIRouter(
    prefix="/api/dashboard",
    tags=["Dashboard"],
)


DashboardUser = Annotated[
    User,
    Depends(require_roles(UserRole.ADMIN, UserRole.AUTHORITY))
]


@router.get(
    "/overview",
    response_model=DashboardOverview,
)
def dashboard_overview(
    db: Annotated[Session, Depends(get_db)],
    current_user: DashboardUser,
):
    return get_dashboard_overview(db)


@router.get(
    "/complaints",
    response_model=ComplaintStatistics,
)
def dashboard_complaints(
    db: Annotated[Session, Depends(get_db)],
    current_user: DashboardUser,
):
    return get_complaint_statistics(db)


@router.get(
    "/devices",
    response_model=DeviceStatistics,
)
def dashboard_devices(
    db: Annotated[Session, Depends(get_db)],
    current_user: DashboardUser,
):
    return get_device_statistics(db)


@router.get(
    "/leakage",
    response_model=LeakageStatistics,
)
def dashboard_leakage(
    db: Annotated[Session, Depends(get_db)],
    current_user: DashboardUser,
):
    return get_leakage_statistics(db)


@router.get(
    "/road-inspection",
    response_model=RoadInspectionStatistics,
)
def dashboard_road_inspection(
    db: Annotated[Session, Depends(get_db)],
    current_user: DashboardUser,
):
    return get_road_inspection_statistics(db)
