from getpass import getpass

from app.database import engine, init_db, SessionLocal
from app.models import User
from app.security import hash_password
from pydantic import EmailStr, TypeAdapter, ValidationError


def create_admin():
    init_db(engine)

    name = input("Admin name: ").strip()
    email = input("Admin email: ").strip().lower()
    password = getpass("Admin password: ")

    try:
        email = TypeAdapter(EmailStr).validate_python(email)
    except ValidationError:
        print("Invalid email")
        return

    if not name or len(name) > 100:
        print("Invalid name")
        return

    if not 8 <= len(password) <= 128:
        print("Password must contain 8 to 128 characters")
        return

    with SessionLocal() as db:
        existing = db.query(User).filter_by(email=email).first()

        if existing:
            print("Email already registered")
            return

        admin = User(
            name=name,
            email=email,
            password_hash=hash_password(password),
            role="ADMIN"
        )

        db.add(admin)
        db.commit()

        print("Admin account created successfully")


if __name__ == "__main__":
    create_admin()
