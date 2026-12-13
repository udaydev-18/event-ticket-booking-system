from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime, Boolean, CheckConstraint
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default="USER", nullable=False)
    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        nullable=False
    )

class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True)
    event_code = Column(String(50), unique=True, nullable=False)
    name = Column(String(150), nullable=False)
    venue = Column(String(200), nullable=False)
    category = Column(String(100), nullable=False)
    event_date_time = Column(DateTime, nullable=False)
    ticket_price = Column(Integer, nullable=False)
    available_seats = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    __table_args__ = (
        CheckConstraint(
            "ticket_price >= 0",
            name="check_ticket_price"
        ),
        CheckConstraint(
            "available_seats >= 0",
            name="check_available_seats"
        ),
    )
