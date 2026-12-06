
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.enums import UserRole
from app.schemas.auth import RegisterRequest
from app.core.security import hash_password, verify_password, create_access_token


def register_user(db: Session, user_data: RegisterRequest) -> User:
    """Register a new citizen account."""

    email = str(user_data.email).strip().lower()

    # Check whether email already exists
    existing_user = db.query(User).filter(User.email == email).first()

    if existing_user:
        raise ValueError("Email is already registered")

    # Public registration always creates a CITIZEN
    new_user = User(
        full_name=user_data.full_name.strip(),
        email=email,
        phone_number=user_data.phone_number,
        hashed_password=hash_password(user_data.password),
        role=UserRole.CITIZEN,
        is_active=True,
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user

    except Exception:
        db.rollback()
        raise


def authenticate_user(
    db: Session,
    email: str,
    password: str,
) -> User | None:
    """Verify user credentials."""

    normalized_email = email.strip().lower()

    user = db.query(User).filter(
        User.email == normalized_email
    ).first()

    if not user:
        return None

    if not user.is_active:
        return None

    if not verify_password(password, user.hashed_password):
        return None

    return user


def generate_user_token(user: User) -> str:
    """Generate JWT token for an authenticated user."""

    return create_access_token(
        user_id=user.id,
        role=user.role.value,
    )
