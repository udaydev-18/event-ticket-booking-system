from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserRegister(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

from datetime import datetime, timezone
from pydantic import field_validator


class EventCreate(BaseModel):
    event_code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=150)
    venue: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=100)
    event_date_time: datetime
    ticket_price: int = Field(ge=0, strict=True)
    available_seats: int = Field(ge=0, strict=True)

    @field_validator("event_code", "name", "venue", "category")
    @classmethod
    def validate_text(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Field cannot be empty")
        return value

    @field_validator("event_date_time")
    @classmethod
    def validate_date(cls, value):
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)

        value = value.astimezone(timezone.utc)

        if value <= datetime.now(timezone.utc):
            raise ValueError("Event must be in the future")

        return value.replace(tzinfo=None)


class EventUpdate(BaseModel):
    event_code: str | None = Field(
        default=None, min_length=1, max_length=50
    )
    name: str | None = Field(
        default=None, min_length=1, max_length=150
    )
    venue: str | None = Field(
        default=None, min_length=1, max_length=200
    )
    category: str | None = Field(
        default=None, min_length=1, max_length=100
    )
    event_date_time: datetime | None = None
    ticket_price: int | None = Field(
        default=None, ge=0, strict=True
    )

    @field_validator("event_code", "name", "venue", "category")
    @classmethod
    def validate_text(cls, value):
        if value is None:
            raise ValueError("Field cannot be null")
        return EventCreate.validate_text(value)

    @field_validator("event_date_time")
    @classmethod
    def validate_date(cls, value):
        if value is None:
            raise ValueError("Date cannot be null")
        return EventCreate.validate_date(value)

    @field_validator("ticket_price")
    @classmethod
    def validate_price(cls, value):
        if value is None:
            raise ValueError("Price cannot be null")
        return value


class EventResponse(BaseModel):
    id: int
    event_code: str
    name: str
    venue: str
    category: str
    event_date_time: datetime
    ticket_price: int
    available_seats: int
    is_active: bool

    model_config = ConfigDict(from_attributes=True)

    @field_validator("event_date_time")
    @classmethod
    def include_timezone(cls, value):
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value
class BookingCreate(BaseModel):
    tickets: int = Field(gt=0, strict=True)


class AddSeats(BaseModel):
    seats: int = Field(gt=0, strict=True)


class BookingResponse(BaseModel):
    id: int
    user_id: int
    event_id: int
    tickets: int
    total_price: int
    booked_at: datetime
    status: str
    event: EventResponse

    model_config = ConfigDict(from_attributes=True)

    @field_validator("booked_at")
    @classmethod
    def include_timezone(cls, value):
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value
