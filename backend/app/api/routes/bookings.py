from fastapi import APIRouter

from app.api.deps import CurrentUser, SessionDep
from app.repositories.booking_repository import BookingRepository
from app.schemas.dto import BookingRequest, BookingResponse, QuoteRequest, QuoteResponse
from app.services.booking_mapper import to_booking_response
from app.services.reservation_facade import ReservationFacade

router = APIRouter(prefix="/api/bookings", tags=["Rezervasyon"])


@router.post("/quote", response_model=QuoteResponse)
def quote(body: QuoteRequest, session: SessionDep, _user: CurrentUser):
    return ReservationFacade(session).quote(body.event_id, body.seat_codes)


@router.post("", response_model=BookingResponse, status_code=201)
def create_booking(body: BookingRequest, session: SessionDep, user: CurrentUser):
    return ReservationFacade(session).reserve(user, body.event_id, body.seat_codes, body.payment)


@router.get("/me", response_model=list[BookingResponse])
def my_bookings(session: SessionDep, user: CurrentUser):
    return [to_booking_response(session, b) for b in BookingRepository(session).list_for_user(user.id)]


@router.post("/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(booking_id: int, session: SessionDep, user: CurrentUser):
    return ReservationFacade(session).cancel(user, booking_id)
