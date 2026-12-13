import pytest
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import create_db_engine
from app.models import Base, User


@pytest.fixture
def db():
    engine = create_db_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    try:
        with Session(engine) as session:
            yield session
    finally:
        engine.dispose()


def test_create_user(db):
    user = User(
        name="Uday",
        email="uday@example.com",
        password_hash="test_hash"
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    assert user.id is not None
    assert user.name == "Uday"
    assert user.email == "uday@example.com"
    assert user.password_hash == "test_hash"
    assert user.role == "USER"
    assert user.created_at is not None


def test_duplicate_email_not_allowed(db):
    user1 = User(
        name="User One",
        email="user@example.com",
        password_hash="hash1"
    )

    user2 = User(
        name="User Two",
        email="user@example.com",
        password_hash="hash2"
    )

    db.add(user1)
    db.commit()

    db.add(user2)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_create_admin(db):
    admin = User(
        name="Admin",
        email="admin@example.com",
        password_hash="admin_hash",
        role="ADMIN"
    )

    db.add(admin)
    db.commit()
    db.refresh(admin)

    assert admin.role == "ADMIN"
