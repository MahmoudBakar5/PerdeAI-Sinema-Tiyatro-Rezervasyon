"""Rezervasyon kayıtlarını API yanıtına dönüştürür."""
from sqlmodel import Session

from app.models.entities import Booking, Event, User
from app.patterns.ticket_factory import TicketFactory
from app.repositories.ticket_repository import TicketRepository
from app.schemas.dto import BookingResponse, TicketResponse
from app.domain.seat_layout import seat_sort_key


def to_booking_response(session: Session, booking: Booking, with_qr: bool = True) -> BookingResponse:
    event = session.get(Event, booking.event_id)
    user = session.get(User, booking.user_id)
    factory = TicketFactory.for_category(event.category)
    records = TicketRepository(session).list_for_booking(booking.id)

    tickets = []
    for record in sorted(records, key=lambda r: seat_sort_key(r.seat_code)):
        issued = factory.create_ticket(record.ticket_code, record.seat_code, record.price)
        tickets.append(
            TicketResponse(
                ticket_code=issued.ticket_code,
                seat_code=issued.seat_code,
                price=issued.price,
                type_label=issued.type_label,
                entry_note=issued.entry_note,
                qr_code=issued.qr_code if with_qr else None,
                checked_in_at=record.checked_in_at,
            )
        )

    return BookingResponse(
        **booking.model_dump(exclude={"user_id", "seat_summary"}),
        seats=booking.seat_summary.split(","),
        event_title=event.title,
        category=event.category,
        venue=event.venue,
        starts_at=event.starts_at,
        customer_name=user.full_name,
        tickets=tickets,
    )
