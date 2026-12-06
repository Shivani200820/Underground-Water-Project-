
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.complaint import Complaint
from app.models.user import User
from app.models.enums import UserRole, ComplaintStatus
from app.schemas.complaint import (
    ComplaintCreate,
    ComplaintStatusUpdate,
)


def save_changes(db: Session):
    """Commit database changes safely."""
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise


def create_complaint(
    db: Session,
    complaint_data: ComplaintCreate,
    current_user: User,
):
    """Create a complaint for the logged-in citizen."""

    if current_user.role != UserRole.CITIZEN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only citizens can submit complaints",
        )

    new_complaint = Complaint(
        title=complaint_data.title,
        description=complaint_data.description,
        category=complaint_data.category,
        address=complaint_data.address,
        latitude=complaint_data.latitude,
        longitude=complaint_data.longitude,
        image_url=complaint_data.image_url,
        citizen_id=current_user.id,
        status=ComplaintStatus.SUBMITTED,
    )

    db.add(new_complaint)
    save_changes(db)
    db.refresh(new_complaint)

    return new_complaint


def get_my_complaints(
    db: Session,
    current_user: User,
):
    """Return complaints submitted by the logged-in citizen."""

    return (
        db.query(Complaint)
        .filter(Complaint.citizen_id == current_user.id)
        .order_by(Complaint.created_at.desc())
        .all()
    )


def get_all_complaints(db: Session):
    """Return all complaints. Router must restrict this to staff."""

    return (
        db.query(Complaint)
        .order_by(Complaint.created_at.desc())
        .all()
    )


def get_complaint_by_id(
    db: Session,
    complaint_id: int,
    current_user: User,
):
    """Return a complaint only if the user is its owner or staff."""

    complaint = (
        db.query(Complaint)
        .filter(Complaint.id == complaint_id)
        .first()
    )

    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Complaint not found",
        )

    is_owner = complaint.citizen_id == current_user.id

    is_staff = current_user.role in (
        UserRole.ADMIN,
        UserRole.AUTHORITY,
    )

    if not is_owner and not is_staff:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to view this complaint",
        )

    return complaint


def update_complaint_status(
    db: Session,
    complaint_id: int,
    status_data: ComplaintStatusUpdate,
):
    """Update complaint status. Router must restrict this to staff."""

    complaint = (
        db.query(Complaint)
        .filter(Complaint.id == complaint_id)
        .first()
    )

    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Complaint not found",
        )

    complaint.status = status_data.status

    if status_data.status == ComplaintStatus.RESOLVED:
        complaint.resolved_at = datetime.now(timezone.utc)
    else:
        complaint.resolved_at = None

    save_changes(db)
    db.refresh(complaint)

    return complaint


def assign_complaint(
    db: Session,
    complaint_id: int,
    authority_id: int,
):
    """Assign a complaint to an active authority user."""

    complaint = (
        db.query(Complaint)
        .filter(Complaint.id == complaint_id)
        .first()
    )

    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Complaint not found",
        )

    authority = (
        db.query(User)
        .filter(
            User.id == authority_id,
            User.is_active.is_(True),
            User.role == UserRole.AUTHORITY,
        )
        .first()
    )

    if not authority:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Active authority user not found",
        )

    complaint.assigned_to_id = authority.id
    complaint.status = ComplaintStatus.ASSIGNED
    complaint.resolved_at = None

    save_changes(db)
    db.refresh(complaint)

    return complaint
