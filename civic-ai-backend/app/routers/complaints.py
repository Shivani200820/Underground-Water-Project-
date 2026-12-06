
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user, require_roles
from app.models.user import User
from app.models.enums import UserRole
from app.schemas.complaint import (
    ComplaintCreate,
    ComplaintResponse,
    ComplaintStatusUpdate,
)
from app.services.complaint_service import (
    create_complaint,
    get_my_complaints,
    get_all_complaints,
    get_complaint_by_id,
    update_complaint_status,
    assign_complaint,
)


router = APIRouter(
    prefix="/api/complaints",
    tags=["Complaints"],
)


# Citizen: Submit a new complaint
@router.post(
    "/",
    response_model=ComplaintResponse,
    status_code=status.HTTP_201_CREATED,
)
def submit_complaint(
    complaint_data: ComplaintCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[
        User,
        Depends(require_roles(UserRole.CITIZEN)),
    ],
):
    return create_complaint(db, complaint_data, current_user)


# Citizen: View own complaints
@router.get(
    "/my",
    response_model=list[ComplaintResponse],
)
def read_my_complaints(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[
        User,
        Depends(require_roles(UserRole.CITIZEN)),
    ],
):
    return get_my_complaints(db, current_user)


# Admin / Authority: View all complaints
@router.get(
    "/",
    response_model=list[ComplaintResponse],
)
def read_all_complaints(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[
        User,
        Depends(require_roles(UserRole.ADMIN, UserRole.AUTHORITY)),
    ],
):
    return get_all_complaints(db)


# Owner / Admin / Authority: View complaint details
@router.get(
    "/{complaint_id}",
    response_model=ComplaintResponse,
)
def read_complaint(
    complaint_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    return get_complaint_by_id(db, complaint_id, current_user)


# Admin / Authority: Update complaint status
@router.patch(
    "/{complaint_id}/status",
    response_model=ComplaintResponse,
)
def change_complaint_status(
    complaint_id: int,
    status_data: ComplaintStatusUpdate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[
        User,
        Depends(require_roles(UserRole.ADMIN, UserRole.AUTHORITY)),
    ],
):
    return update_complaint_status(db, complaint_id, status_data)


# Admin: Assign complaint to authority
@router.patch(
    "/{complaint_id}/assign/{authority_id}",
    response_model=ComplaintResponse,
)
def assign_complaint_to_authority(
    complaint_id: int,
    authority_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[
        User,
        Depends(require_roles(UserRole.ADMIN)),
    ],
):
    return assign_complaint(db, complaint_id, authority_id)
