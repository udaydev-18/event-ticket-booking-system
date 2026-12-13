from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Booking, User
from app.dependencies import get_current_user
from app.schemas import BookingResponse
from app.services.booking_service import cancel_booking


router = APIRouter(
    prefix="/api/bookings",
    tags=["Bookings"]
)


@router.get("/me", response_model=list[BookingResponse])
def my_bookings(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return db.query(Booking).filter(
        Booking.user_id == user.id
    ).order_by(Booking.booked_at.desc()).all()


@router.post(
    "/{booking_id}/cancel",
    response_model=BookingResponse
)
def cancel(
    booking_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    return cancel_booking(db, user.id, booking_id)
