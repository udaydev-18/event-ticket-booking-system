from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import update, select

from app.models import Event, Booking


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def book_tickets(db, user_id, event_id, tickets):
    try:
        statement = (
            update(Event)
            .where(
                Event.id == event_id,
                Event.is_active.is_(True),
                Event.event_date_time > utc_now(),
                Event.available_seats >= tickets
            )
            .values(
                available_seats=Event.available_seats - tickets
            )
            .returning(Event.ticket_price)
        )

        price = db.execute(statement).scalar_one_or_none()

        if price is None:
            event = db.get(Event, event_id)

            if not event or not event.is_active:
                raise HTTPException(404, "Event not found")

            if event.event_date_time <= utc_now():
                raise HTTPException(400, "Event has already started")

            raise HTTPException(400, "Insufficient available seats")

        booking = Booking(
            user_id=user_id,
            event_id=event_id,
            tickets=tickets,
            total_price=price * tickets,
            status="CONFIRMED"
        )

        db.add(booking)
        db.commit()
        db.refresh(booking)

        return booking

    except Exception:
        db.rollback()
        raise


def cancel_booking(db, user_id, booking_id):
    try:
        booking = db.get(Booking, booking_id)

        if not booking:
            raise HTTPException(404, "Booking not found")

        if booking.user_id != user_id:
            raise HTTPException(403, "You do not own this booking")

        if booking.status == "CANCELLED":
            raise HTTPException(400, "Booking already cancelled")

        if booking.event.event_date_time <= utc_now():
            raise HTTPException(400, "Event has already started")

        statement = (
            update(Booking)
            .where(
                Booking.id == booking_id,
                Booking.user_id == user_id,
                Booking.status == "CONFIRMED",
                Booking.event_id.in_(
                    select(Event.id).where(
                        Event.event_date_time > utc_now()
                    )
                )
            )
            .values(status="CANCELLED")
        )

        result = db.execute(statement)

        if result.rowcount != 1:
            raise HTTPException(400, "Booking cannot be cancelled")

        db.execute(
            update(Event)
            .where(Event.id == booking.event_id)
            .values(
                available_seats=Event.available_seats + booking.tickets
            )
        )

        db.commit()
        db.refresh(booking)

        return booking

    except Exception:
        db.rollback()
        raise
