import pytest
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import create_db_engine
from app.models import Base, User, Event, Booking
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
def create_sample_booking(db, **changes):
    user = User(
        name="Booking User",
        email="booking@example.com",
        password_hash="test_hash"
    )

    event = create_sample_event()

    db.add_all([user, event])
    db.commit()

    booking_data = {
        "user_id": user.id,
        "event_id": event.id,
        "tickets": 2,
        "total_price": 100000
    }

    booking_data.update(changes)

    return Booking(**booking_data)


def test_create_booking(db):
    booking = create_sample_booking(db)

    db.add(booking)
    db.commit()
    db.refresh(booking)

    assert booking.id is not None
    assert booking.user_id is not None
    assert booking.event_id is not None
    assert booking.tickets == 2
    assert booking.total_price == 100000
    assert booking.status == "CONFIRMED"
    assert booking.booked_at is not None


def test_zero_tickets_not_allowed(db):
    booking = create_sample_booking(db, tickets=0)

    db.add(booking)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_negative_tickets_not_allowed(db):
    booking = create_sample_booking(db, tickets=-2)

    db.add(booking)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_negative_total_price_not_allowed(db):
    booking = create_sample_booking(
        db, total_price=-1000
    )

    db.add(booking)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_cancelled_booking_status(db):
    booking = create_sample_booking(db)

    db.add(booking)
    db.commit()

    booking.status = "CANCELLED"

    db.commit()
    db.refresh(booking)

    assert booking.status == "CANCELLED"


def test_invalid_booking_status_not_allowed(db):
    booking = create_sample_booking(
        db, status="INVALID"
    )

    db.add(booking)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()
def test_booking_invalid_user_id(db):
    booking = create_sample_booking(
        db, user_id=99999
    )

    db.add(booking)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_booking_invalid_event_id(db):
    booking = create_sample_booking(
        db, event_id=99999
    )

    db.add(booking)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()
def test_booking_user_relationship(db):
    booking = create_sample_booking(db)

    db.add(booking)
    db.commit()

    assert booking.user.name == "Booking User"
    assert booking in booking.user.bookings


def test_booking_event_relationship(db):
    booking = create_sample_booking(db)

    db.add(booking)
    db.commit()

    assert booking.event.name == "Music Concert"
    assert booking in booking.event.bookings
def test_invalid_user_role_not_allowed(db):
    user = User(
        name="Invalid User",
        email="invalid@example.com",
        password_hash="test_hash",
        role="SUPERADMIN"
    )

    db.add(user)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()
def test_fractional_tickets_not_allowed(db):
    booking = create_sample_booking(
        db, tickets=2.5
    )

    db.add(booking)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_fractional_seats_not_allowed(db):
    event = create_sample_event(
        available_seats=10.5
    )

    db.add(event)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_fractional_ticket_price_not_allowed(db):
    event = create_sample_event(
        ticket_price=50000.5
    )

    db.add(event)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


def test_fractional_total_price_not_allowed(db):
    booking = create_sample_booking(
        db, total_price=100000.5
    )

    db.add(booking)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()
