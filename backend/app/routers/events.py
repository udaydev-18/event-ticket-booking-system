from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import Event, User
from app.dependencies import get_current_user, require_admin
from app.schemas import EventCreate, EventUpdate, EventResponse


router = APIRouter(prefix="/api/events", tags=["Events"])


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def normalize_date(value):
    if value.tzinfo is None:
        return value

    return value.astimezone(timezone.utc).replace(tzinfo=None)


def find_event(db, event_id):
    event = db.query(Event).filter_by(
        id=event_id,
        is_active=True
    ).first()

    if not event:
        raise HTTPException(404, "Event not found")

    return event


@router.post("", response_model=EventResponse, status_code=201)
def create_event(
    data: EventCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    event = Event(**data.model_dump())

    db.add(event)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Event code already exists")

    db.refresh(event)
    return event


@router.get("", response_model=list[EventResponse])
def list_events(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    query = db.query(Event).filter(
        Event.is_active.is_(True)
    )

    if user.role != "ADMIN":
        query = query.filter(
            Event.event_date_time > utc_now()
        )

    return query.order_by(Event.event_date_time).all()


@router.get("/search", response_model=list[EventResponse])
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    min_price: int | None = Query(default=None, ge=0),
    max_price: int | None = Query(default=None, ge=0),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    query = db.query(Event).filter(
        Event.is_active.is_(True)
    )

    if user.role != "ADMIN":
        query = query.filter(
            Event.event_date_time > utc_now()
        )

    if name:
        query = query.filter(
            Event.name.ilike(f"%{name}%")
        )

    if venue:
        query = query.filter(
            Event.venue.ilike(f"%{venue}%")
        )

    if category:
        query = query.filter(
            Event.category.ilike(f"%{category}%")
        )

    if start_date and end_date:
        if normalize_date(start_date) > normalize_date(end_date):
            raise HTTPException(422, "Invalid date range")

    if min_price is not None and max_price is not None:
        if min_price > max_price:
            raise HTTPException(422, "Invalid price range")

    if start_date:
        query = query.filter(
            Event.event_date_time >= normalize_date(start_date)
        )

    if end_date:
        query = query.filter(
            Event.event_date_time <= normalize_date(end_date)
        )

    if min_price is not None:
        query = query.filter(Event.ticket_price >= min_price)

    if max_price is not None:
        query = query.filter(Event.ticket_price <= max_price)

    return query.order_by(Event.event_date_time).all()


@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    data: EventUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    event = find_event(db, event_id)

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(event, key, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Event code already exists")

    db.refresh(event)
    return event


@router.delete("/{event_id}", status_code=204)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    event = find_event(db, event_id)

    event.is_active = False
    db.commit()
from sqlalchemy import update
from app.schemas import BookingCreate, BookingResponse, AddSeats
from app.services.booking_service import book_tickets


@router.post(
    "/{event_id}/book",
    response_model=BookingResponse,
    status_code=201
)
def book_event(
    event_id: int,
    data: BookingCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return book_tickets(
        db, user.id, event_id, data.tickets
    )


@router.post(
    "/{event_id}/add-seats",
    response_model=EventResponse
)
def add_seats(
    event_id: int,
    data: AddSeats,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    result = db.execute(
        update(Event)
        .where(
            Event.id == event_id,
            Event.is_active.is_(True)
        )
        .values(
            available_seats=Event.available_seats + data.seats
        )
    )

    if result.rowcount != 1:
        db.rollback()
        raise HTTPException(404, "Event not found")

    db.commit()

    event = db.get(Event, event_id)
    db.refresh(event)

    return event
