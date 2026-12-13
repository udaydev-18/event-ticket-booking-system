import pytest
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import create_db_engine
from app.models import Base, User, Event
from datetime import datetime, timedelta, timezone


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

def create_sample_event(**changes):
    event_data = {
        "event_code": "EVT001",
        "name": "Music Concert",
        "venue": "Kurnool Convention Centre",
        "category": "Entertainment",
        "event_date_time": (
            datetime.now(timezone.utc) + timedelta(days=30)
        ).replace(tzinfo=None),
        "ticket_price": 50000,
        "available_seats": 100
    }

    event_data.update(changes)
    return Event(**event_data)


def test_create_event(db):
    event = create_sample_event()

    db.add(event)
    db.commit()
    db.refresh(event)

    assert event.id is not None
    assert event.event_code == "EVT001"
    assert event.name == "Music Concert"
    assert event.venue == "Kurnool Convention Centre"
    assert event.category == "Entertainment"
    assert event.event_date_time is not None
    assert event.ticket_price == 50000
    assert event.available_seats == 100
    assert event.is_active is True


def test_duplicate_event_code_not_allowed(db):
    event1 = create_sample_event()
    event2 = create_sample_event(name="Tech Conference")

    db.add(event1)
    db.commit()

    db.add(event2)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_negative_ticket_price_not_allowed(db):
    event = create_sample_event(ticket_price=-500)

    db.add(event)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_negative_available_seats_not_allowed(db):
    event = create_sample_event(available_seats=-10)

    db.add(event)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_zero_available_seats_allowed(db):
    event = create_sample_event(available_seats=0)

    db.add(event)
    db.commit()
    db.refresh(event)

    assert event.available_seats == 0
