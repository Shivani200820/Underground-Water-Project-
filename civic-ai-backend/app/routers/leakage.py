
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.models.user import User
from app.models.leakage_alert import LeakageAlert
from app.models.enums import UserRole, AlertStatus
from app.schemas.leakage_alert import LeakageAlertResponse


router = APIRouter(
    prefix="/api/leakage",
    tags=["Leakage Detection"]
)


# ADMIN / AUTHORITY - VIEW ALL AND FILTER ALERTS
@router.get(
    "/alerts",
    response_model=list[LeakageAlertResponse]
)
def get_leakage_alerts(
    device_id: Optional[int] = Query(default=None),
    alert_status: Optional[AlertStatus] = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.AUTHORITY)
    )
):
    query = db.query(LeakageAlert)

    if device_id is not None:
        query = query.filter(
            LeakageAlert.device_id == device_id
        )

    if alert_status is not None:
        query = query.filter(
            LeakageAlert.status == alert_status
        )

    return (
        query
        .order_by(LeakageAlert.detected_at.desc())
        .all()
    )


# ADMIN / AUTHORITY - VIEW SPECIFIC ALERT
@router.get(
    "/alerts/{alert_id}",
    response_model=LeakageAlertResponse
)
def get_leakage_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.AUTHORITY)
    )
):
    alert = (
        db.query(LeakageAlert)
        .filter(LeakageAlert.id == alert_id)
        .first()
    )

    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Leakage alert not found"
        )

    return alert


# ADMIN / AUTHORITY - RESOLVE ALERT
@router.patch(
    "/alerts/{alert_id}/resolve",
    response_model=LeakageAlertResponse
)
def resolve_leakage_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.AUTHORITY)
    )
):
    alert = (
        db.query(LeakageAlert)
        .filter(LeakageAlert.id == alert_id)
        .first()
    )

    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Leakage alert not found"
        )

    if alert.status == AlertStatus.RESOLVED:
        return alert

    try:
        alert.status = AlertStatus.RESOLVED
        alert.resolved_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(alert)

        return alert

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to resolve leakage alert"
        )
