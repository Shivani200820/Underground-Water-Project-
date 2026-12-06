
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.device import Device
from app.models.enums import AlertSeverity, RoadInspectionStatus
from app.models.leakage_alert import LeakageAlert
from app.models.road_inspection_alert import RoadInspectionAlert
from app.models.user import User
from app.models.enums import UserRole

def calculate_inspection_priority(
    leakage_severity: AlertSeverity,
    duration_seconds: float,
    reading_count: int,
) -> AlertSeverity:
    """
    Calculate road inspection priority using project-level rules.
    """

    severity_rank = {
        AlertSeverity.LOW: 1,
        AlertSeverity.MEDIUM: 2,
        AlertSeverity.HIGH: 3,
    }

    rank = severity_rank[leakage_severity]

    # Increase priority for a long-lasting suspected leakage.
    if duration_seconds >= 300:
        rank += 1

    # Increase priority when multiple readings confirm the condition.
    if reading_count >= 5:
        rank += 1

    rank = min(rank, 3)

    reverse_rank = {
        1: AlertSeverity.LOW,
        2: AlertSeverity.MEDIUM,
        3: AlertSeverity.HIGH,
    }

    return reverse_rank[rank]


def create_road_inspection_alert(
    db: Session,
    leakage_alert: LeakageAlert,
    device: Device,
    duration_seconds: float,
    reading_count: int,
) -> RoadInspectionAlert:
    """
    Create one road inspection alert for a leakage alert.
    Prevent duplicate records using leakage_alert_id.
    """

    existing_alert = (
        db.query(RoadInspectionAlert)
        .filter(
            RoadInspectionAlert.leakage_alert_id == leakage_alert.id
        )
        .first()
    )

    if existing_alert:
        return existing_alert

    priority = calculate_inspection_priority(
        leakage_severity=leakage_alert.severity,
        duration_seconds=duration_seconds,
        reading_count=reading_count,
    )

    inspection_alert = RoadInspectionAlert(
        leakage_alert_id=leakage_alert.id,
        assigned_to=None,
        severity=priority,
        location=device.location or leakage_alert.location or "Unknown",
        description=(
            f"Road inspection required due to suspected underground "
            f"water leakage. Leakage severity: "
            f"{leakage_alert.severity.value}. "
            f"Flow difference: {leakage_alert.flow_difference}."
        ),
        latitude=device.latitude,
        longitude=device.longitude,
        status=RoadInspectionStatus.PENDING_INSPECTION,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )

    db.add(inspection_alert)
    db.flush()

    return inspection_alert


def get_road_inspection_alerts(
    db: Session,
    status: RoadInspectionStatus | None = None,
    severity: AlertSeverity | None = None,
):
    query = db.query(RoadInspectionAlert)

    if status is not None:
        query = query.filter(
            RoadInspectionAlert.status == status
        )

    if severity is not None:
        query = query.filter(
            RoadInspectionAlert.severity == severity
        )

    return query.order_by(
        RoadInspectionAlert.created_at.desc()
    ).all()


def get_road_inspection_alert(
    db: Session,
    alert_id: int,
) -> RoadInspectionAlert | None:
    return (
        db.query(RoadInspectionAlert)
        .filter(RoadInspectionAlert.id == alert_id)
        .first()
    )


def assign_road_inspection(
    db: Session,
    alert: RoadInspectionAlert,
    authority_id: int,
) -> RoadInspectionAlert:
    authority = (
        db.query(User)
        .filter(
            User.id == authority_id,
            User.is_active.is_(True),
            User.role == UserRole.AUTHORITY,
        )
        .first()
    )

    if authority is None:
        raise ValueError(
            "Active Authority user not found."
        )

    if alert.status == RoadInspectionStatus.RESOLVED:
        raise ValueError(
            "Resolved inspection cannot be assigned."
        )

    alert.assigned_to = authority.id
    alert.status = RoadInspectionStatus.ASSIGNED
    alert.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(alert)

    return alert


def resolve_road_inspection(
    db: Session,
    alert: RoadInspectionAlert,
) -> RoadInspectionAlert:
    if alert.status == RoadInspectionStatus.RESOLVED:
        raise ValueError(
            "Inspection is already resolved."
        )

    if alert.assigned_to is None:
        raise ValueError(
            "Inspection must be assigned before resolution."
        )

    alert.status = RoadInspectionStatus.RESOLVED
    alert.inspected_at = datetime.now(timezone.utc)
    alert.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(alert)

    return alert
