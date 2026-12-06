
from datetime import datetime

from sqlalchemy.orm import Session

from app.models.complaint import Complaint
from app.models.leakage_alert import LeakageAlert
from app.models.road_inspection_alert import RoadInspectionAlert
from app.models.enums import (
    ComplaintStatus,
    AlertStatus,
    AlertSeverity,
    RoadInspectionStatus,
)


def get_complaint_report(
    db: Session,
    status: ComplaintStatus | None = None,
    category: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    assigned_to_id: int | None = None,
    skip: int = 0,
    limit: int = 100,
):
    query = db.query(Complaint)

    if status is not None:
        query = query.filter(Complaint.status == status)

    if category is not None:
        query = query.filter(Complaint.category == category)

    if date_from is not None:
        query = query.filter(Complaint.created_at >= date_from)

    if date_to is not None:
        query = query.filter(Complaint.created_at <= date_to)

    if assigned_to_id is not None:
        query = query.filter(
            Complaint.assigned_to_id == assigned_to_id
        )

    return (
        query.order_by(Complaint.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_leakage_report(
    db: Session,
    status: AlertStatus | None = None,
    severity: AlertSeverity | None = None,
    device_id: int | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    skip: int = 0,
    limit: int = 100,
):
    query = db.query(LeakageAlert)

    if status is not None:
        query = query.filter(LeakageAlert.status == status)

    if severity is not None:
        query = query.filter(LeakageAlert.severity == severity)

    if device_id is not None:
        query = query.filter(LeakageAlert.device_id == device_id)

    if date_from is not None:
        query = query.filter(LeakageAlert.detected_at >= date_from)

    if date_to is not None:
        query = query.filter(LeakageAlert.detected_at <= date_to)

    return (
        query.order_by(LeakageAlert.detected_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_road_inspection_report(
    db: Session,
    status: RoadInspectionStatus | None = None,
    severity: AlertSeverity | None = None,
    assigned_to: int | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    skip: int = 0,
    limit: int = 100,
):
    query = db.query(RoadInspectionAlert)

    if status is not None:
        query = query.filter(RoadInspectionAlert.status == status)

    if severity is not None:
        query = query.filter(RoadInspectionAlert.severity == severity)

    if assigned_to is not None:
        query = query.filter(
            RoadInspectionAlert.assigned_to == assigned_to
        )

    if date_from is not None:
        query = query.filter(RoadInspectionAlert.created_at >= date_from)

    if date_to is not None:
        query = query.filter(RoadInspectionAlert.created_at <= date_to)

    return (
        query.order_by(RoadInspectionAlert.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
