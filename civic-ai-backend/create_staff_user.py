
from getpass import getpass

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.user import User
from app.models.enums import UserRole


def create_staff_user():
    db = SessionLocal()

    try:
        print("\n=== Civic AI Staff Account Setup ===")

        role_input = input(
            "Enter role (ADMIN / AUTHORITY): "
        ).strip().upper()

        if role_input not in ("ADMIN", "AUTHORITY"):
            print("Invalid role!")
            return

        role = UserRole(role_input)

        full_name = input("Enter full name: ").strip()
        email = input("Enter email: ").strip().lower()
        phone_number = input(
            "Enter phone number (optional): "
        ).strip() or None

        if not full_name or not email:
            print("Name and email are required!")
            return

        existing_user = db.query(User).filter(
            User.email == email
        ).first()

        if existing_user:
            print("This email is already registered!")
            return

        password = getpass("Enter password (minimum 12 characters): ")
        confirm_password = getpass("Confirm password: ")

        if len(password) < 12:
            print("Password must contain at least 12 characters!")
            return

        if password != confirm_password:
            print("Passwords do not match!")
            return

        staff_user = User(
            full_name=full_name,
            email=email,
            phone_number=phone_number,
            hashed_password=hash_password(password),
            role=role,
            is_active=True,
        )

        db.add(staff_user)
        db.commit()
        db.refresh(staff_user)

        print("\nStaff account created successfully!")
        print("User ID:", staff_user.id)
        print("Role:", staff_user.role.value)
        print("Email:", staff_user.email)

    except Exception as error:
        db.rollback()
        print("Error:", error)

    finally:
        db.close()


if __name__ == "__main__":
    create_staff_user()
