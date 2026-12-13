"""SQLModel tablo tanımları. Zamanlar yerel saat olarak (saat dilimsiz) saklanır."""
from datetime import datetime

from pydantic import NaiveDatetime
from sqlalchemy import UniqueConstraint
from sqlmodel import Field, SQLModel


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True, max_length=30)
    full_name: str = Field(max_length=80)
    password_hash: str
    role: str = Field(default="customer")  # "admin" | "customer"
    created_at: NaiveDatetime = Field(default_factory=datetime.now)


class Event(SQLModel, table=True):
    __tablename__ = "events"

    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(max_length=120)
    category: str = Field(index=True)  # "cinema" | "theatre"
    genre: str
    description: str
    venue: str
    starts_at: NaiveDatetime = Field(index=True)
    duration_min: int
    base_price: int  # Türk Lirası
    rating: float = 0.0
    tags: str = ""  # virgülle ayrılmış anahtar kelimeler
    poster_color: str = "#7c3aed"
    is_active: bool = True
    is_demo: bool = False


class Booking(SQLModel, table=True):
    __tablename__ = "bookings"

    id: int | None = Field(default=None, primary_key=True)
    code: str = Field(unique=True, index=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    event_id: int = Field(foreign_key="events.id", index=True)
    seat_summary: str  # iptal sonrasında da geçmişte görünmesi için saklanır
    total_price: int
    pricing_name: str
    status: str = Field(default="confirmed")  # "confirmed" | "cancelled"
    payment_reference: str
    card_last4: str
    created_at: NaiveDatetime = Field(default_factory=datetime.now)


class Ticket(SQLModel, table=True):
    """Satılmış her koltuk bir bilettir. Benzersizlik kısıtı çifte satışı engeller."""

    __tablename__ = "tickets"
    __table_args__ = (UniqueConstraint("event_id", "seat_code", name="uq_ticket_event_seat"),)

    id: int | None = Field(default=None, primary_key=True)
    booking_id: int = Field(foreign_key="bookings.id", index=True)
    event_id: int = Field(foreign_key="events.id", index=True)
    seat_code: str
    price: int
    ticket_code: str = Field(unique=True, index=True)
    checked_in_at: NaiveDatetime | None = None
