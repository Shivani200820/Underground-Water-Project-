
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.complaint import Complaint
from app.models.device import Device
from app.models.leakage_alert import LeakageAlert
from app.models.road_inspection_alert import RoadInspectionAlert

from app.models.enums import (
    ComplaintStatus,
    DeviceStatus,
    AlertStatus,
    RoadInspectionStatus,
)


def get_complaint_statistics(db: Session):

    total = db.query(func.count(Complaint.id)).scalar() or 0

    pending = db.query(func.count(Complaint.id)).filter(
        Complaint.status.in_([
            ComplaintStatus.SUBMITTED,
            ComplaintStatus.IN_REVIEW,
            ComplaintStatus.ASSIGNED,
        ])
    ).scalar() or 0

    resolved = db.query(func.count(Complaint.id)).filter(
        Complaint.status == ComplaintStatus.RESOLVED
    ).scalar() or 0

    rejected = db.query(func.count(Complaint.id)).filter(
        Complaint.status == ComplaintStatus.REJECTED
    ).scalar() or 0

    return {
        "total_complaints": total,
        "pending_complaints": pending,
        "resolved_complaints": resolved,
        "rejected_complaints": rejected,
    }


def get_device_statistics(db: Session):

    total = db.query(func.count(Device.id)).scalar() or 0

    online = db.query(func.count(Device.id)).filter(
        Device.status == DeviceStatus.ONLINE
    ).scalar() or 0

    offline = db.query(func.count(Device.id)).filter(
        Device.status == DeviceStatus.OFFLINE
    ).scalar() or 0

    maintenance = db.query(func.count(Device.id)).filter(
        Device.status == DeviceStatus.MAINTENANCE
    ).scalar() or 0

    return {
        "total_devices": total,
        "online_devices": online,
        "offline_devices": offline,
        "maintenance_devices": maintenance,
    }


def get_leakage_statistics(db: Session):

    total = db.query(func.count(LeakageAlert.id)).scalar() or 0

    active = db.query(func.count(LeakageAlert.id)).filter(
        LeakageAlert.status == AlertStatus.ACTIVE
    ).scalar() or 0

    resolved = db.query(func.count(LeakageAlert.id)).filter(
        LeakageAlert.status == AlertStatus.RESOLVED
    ).scalar() or 0

    return {
        "total_leakage_alerts": total,
        "active_leakage_alerts": active,
        "resolved_leakage_alerts": resolved,
    }


def get_road_inspection_statistics(db: Session):

    total = db.query(
        func.count(RoadInspectionAlert.id)
    ).scalar() or 0

    pending = db.query(
        func.count(RoadInspectionAlert.id)
    ).filter(
        RoadInspectionAlert.status.in_([
            RoadInspectionStatus.PENDING_INSPECTION,
            RoadInspectionStatus.ASSIGNED,
        ])
    ).scalar() or 0

    resolved = db.query(
        func.count(RoadInspectionAlert.id)
    ).filter(
        RoadInspectionAlert.status == RoadInspectionStatus.RESOLVED
    ).scalar() or 0

    return {
        "total_road_inspections": total,
        "pending_road_inspections": pending,
        "resolved_road_inspections": resolved,
    }


def get_dashboard_overview(db: Session):

    return {
        **get_complaint_statistics(db),
        **get_device_statistics(db),
        **get_leakage_statistics(db),
        **get_road_inspection_statistics(db),
    }
