"""İstek ve yanıt şemaları."""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

Category = Literal["cinema", "theatre"]


class Request(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


# --- Kimlik doğrulama ---
class LoginRequest(Request):
    username: str = Field(min_length=1, max_length=30)
    password: str = Field(min_length=1, max_length=128)


class RegisterRequest(Request):
    username: str = Field(min_length=3, max_length=30, pattern=r"^[A-Za-z0-9_.]+$")
    full_name: str = Field(min_length=2, max_length=80)
    password: str = Field(min_length=6, max_length=128)


class UserResponse(BaseModel):
    id: int
    username: str
    full_name: str
    role: str


class AuthResponse(BaseModel):
    token: str
    user: UserResponse


# --- Etkinlik ve koltuk ---
class EventResponse(BaseModel):
    id: int
    title: str
    category: str
    genre: str
    description: str
    venue: str
    starts_at: datetime
    duration_min: int
    base_price: int
    rating: float
    tags: list[str]
    poster_color: str
    is_active: bool
    price_from: int
    pricing_name: str
    sold_seats: int
    available_seats: int


class SeatResponse(BaseModel):
    code: str
    row: str
    number: int
    zone: str
    zone_label: str
    price: int
    occupied: bool


class SeatMapResponse(BaseModel):
    event_id: int
    rows: int
    seats_per_row: int
    pricing_name: str
    seats: list[SeatResponse]


class SeatSuggestionRequest(Request):
    count: int = Field(ge=1, le=6)
    strategy: Literal["optimal_center", "economic"]


class SeatSuggestionResponse(BaseModel):
    strategy: str
    strategy_label: str
    seats: list[str]
    adjacent: bool
    total_price: int


# --- Rezervasyon ---
class QuoteRequest(Request):
    event_id: int
    seat_codes: list[str] = Field(min_length=1, max_length=6)


class QuoteResponse(BaseModel):
    pricing_name: str
    prices: dict[str, int]
    total_price: int


class PaymentInfo(Request):
    card_holder: str = Field(min_length=3, max_length=80)
    card_number: str = Field(min_length=16, max_length=23)
    expiry: str = Field(pattern=r"^(0[1-9]|1[0-2])/\d{2}$")
    cvv: str = Field(pattern=r"^\d{3}$")


class BookingRequest(QuoteRequest):
    payment: PaymentInfo


class TicketResponse(BaseModel):
    ticket_code: str
    seat_code: str
    price: int
    type_label: str
    entry_note: str
    qr_code: str | None  # yönetici listesinde üretilmez
    checked_in_at: datetime | None


class BookingResponse(BaseModel):
    id: int
    code: str
    status: str
    event_id: int
    event_title: str
    category: str
    venue: str
    starts_at: datetime
    seats: list[str]
    total_price: int
    pricing_name: str
    payment_reference: str
    card_last4: str
    created_at: datetime
    customer_name: str
    tickets: list[TicketResponse]


# --- Öneri ---
class RecommendationRequest(Request):
    query: str = Field(default="", max_length=200)


class RecommendationResponse(BaseModel):
    event: EventResponse
    score: float
    reasons: list[str]


# --- Yönetim ---
class EventInput(Request):
    title: str = Field(min_length=2, max_length=120)
    category: Category
    genre: str = Field(min_length=2, max_length=40)
    description: str = Field(min_length=10, max_length=600)
    venue: str = Field(min_length=2, max_length=80)
    starts_at: datetime
    duration_min: int = Field(ge=30, le=360)
    base_price: int = Field(ge=1, le=10_000)
    rating: float = Field(default=0.0, ge=0, le=10)
    tags: list[str] = Field(default_factory=list, max_length=10)
    poster_color: str = Field(default="#7c3aed", pattern=r"^#[0-9a-fA-F]{6}$")
    is_active: bool = True

    @field_validator("starts_at")
    @classmethod
    def to_local_naive(cls, value: datetime) -> datetime:
        return value.astimezone().replace(tzinfo=None) if value.tzinfo else value


class CheckInRequest(Request):
    code: str = Field(min_length=4, max_length=60)


class CheckInResponse(BaseModel):
    message: str
    ticket_code: str
    seat_code: str
    event_title: str
    customer_name: str
    checked_in_at: datetime


class EventStat(BaseModel):
    event_id: int
    title: str
    sold: int
    occupancy: float
    revenue: int


class CategoryStat(BaseModel):
    category: str
    tickets: int
    revenue: int


class DailyStat(BaseModel):
    date: str
    tickets: int
    revenue: int


class StatsResponse(BaseModel):
    total_revenue: int
    tickets_sold: int
    checked_in: int
    active_events: int
    customers: int
    events: list[EventStat]
    categories: list[CategoryStat]
    daily: list[DailyStat]
