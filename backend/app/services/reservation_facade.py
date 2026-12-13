"""Facade deseni: rezervasyonun tüm alt sistemlerini tek arayüzde toplar."""
from datetime import datetime

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app.core.config import settings
from app.core.exceptions import ConflictError, NotFoundError, PaymentError, ValidationError
from app.domain.seat_layout import normalize_seat_code, seat_sort_key
from app.models.entities import Booking, Event, Ticket, User
from app.patterns.observer import SeatSubject, seat_subject
from app.patterns.pricing_strategy import PricingStrategy, select_pricing_strategy
from app.patterns.ticket_factory import TicketFactory, random_code
from app.repositories.booking_repository import BookingRepository
from app.repositories.ticket_repository import TicketRepository
from app.schemas.dto import BookingResponse, PaymentInfo, QuoteResponse
from app.services.booking_mapper import to_booking_response
from app.services.event_service import EventService
from app.services.payment_service import PaymentGateway

_SEAT_TAKEN = "Seçtiğiniz koltuklardan biri az önce satıldı. Lütfen başka koltuk seçin."


class ReservationFacade:
    """İstemci yalnızca quote / reserve / cancel çağırır.

    Arkada etkinlik doğrulama, fiyatlandırma (Strategy), ödeme, bilet üretimi
    (Factory Method), kalıcılık (Repository) ve canlı bildirim (Observer) çalışır.
    """

    def __init__(
        self,
        session: Session,
        payment_gateway: PaymentGateway | None = None,
        subject: SeatSubject = seat_subject,
    ) -> None:
        self.session = session
        self.bookings = BookingRepository(session)
        self.tickets = TicketRepository(session)
        self.events = EventService(session)
        self.payments = payment_gateway or PaymentGateway()
        self.subject = subject

    def quote(self, event_id: int, seat_codes: list[str]) -> QuoteResponse:
        _, pricing, prices = self._price_seats(event_id, seat_codes)
        return QuoteResponse(pricing_name=pricing.name, prices=prices, total_price=sum(prices.values()))

    def reserve(
        self, user: User, event_id: int, seat_codes: list[str], payment: PaymentInfo
    ) -> BookingResponse:
        event, pricing, prices = self._price_seats(event_id, seat_codes)
        if self.tickets.occupied_seats(event_id) & prices.keys():
            raise ConflictError(_SEAT_TAKEN)

        total = sum(prices.values())
        booking = Booking(
            code=f"PRD-{random_code(8)}",
            user_id=user.id,
            event_id=event_id,
            seat_summary=",".join(prices),
            total_price=total,
            pricing_name=pricing.name,
            payment_reference="",
            card_last4="",
        )
        factory = TicketFactory.for_category(event.category)
        try:
            self.bookings.add(booking)
            for code, price in prices.items():
                issued = factory.issue(code, price)
                self.tickets.add(
                    Ticket(
                        booking_id=booking.id,
                        event_id=event_id,
                        seat_code=code,
                        price=price,
                        ticket_code=issued.ticket_code,
                    )
                )
            # Koltuklar bu transaction'da ayrıldıktan SONRA ödeme alınır; böylece
            # koltuğu kaybeden müşteriden ücret çekilmez.
            receipt = self.payments.charge(payment, total)
            booking.payment_reference = receipt.reference
            booking.card_last4 = receipt.card_last4
            self.session.commit()
        except PaymentError:
            self.session.rollback()
            raise
        except IntegrityError:
            # Eşzamanlı satışta UNIQUE(event_id, seat_code) son savunma hattıdır.
            self.session.rollback()
            raise ConflictError(_SEAT_TAKEN) from None

        self._broadcast("seats_sold", event_id, list(prices))
        return to_booking_response(self.session, booking)

    def cancel(self, user: User, booking_id: int) -> BookingResponse:
        booking = self.bookings.get(booking_id)
        if booking is None or (user.role != "admin" and booking.user_id != user.id):
            raise NotFoundError("Rezervasyon bulunamadı.")
        if booking.status == "cancelled":
            raise ConflictError("Bu rezervasyon zaten iptal edilmiş.")
        event = self.events.require_event(booking.event_id)
        if event.starts_at <= datetime.now():
            raise ConflictError("Başlamış bir seansın rezervasyonu iptal edilemez.")
        records = self.tickets.list_for_booking(booking.id)
        if any(record.checked_in_at for record in records):
            raise ConflictError("Girişi yapılmış bilet içeren rezervasyon iptal edilemez.")

        released = [record.seat_code for record in records]
        for record in records:
            self.tickets.delete(record)
        booking.status = "cancelled"
        self.session.add(booking)
        self.session.commit()

        self._broadcast("seats_released", booking.event_id, released)
        return to_booking_response(self.session, booking)

    def _price_seats(
        self, event_id: int, seat_codes: list[str]
    ) -> tuple[Event, PricingStrategy, dict[str, int]]:
        event = self.events.require_bookable(event_id)
        codes = [normalize_seat_code(code) for code in seat_codes]
        if not codes:
            raise ValidationError("En az bir koltuk seçmelisiniz.")
        if len(set(codes)) != len(codes):
            raise ValidationError("Aynı koltuk birden fazla seçilemez.")
        if len(codes) > settings.max_seats_per_booking:
            raise ValidationError(f"Tek seferde en fazla {settings.max_seats_per_booking} koltuk alınabilir.")
        pricing = select_pricing_strategy(event.starts_at)
        prices = {
            code: pricing.price_for(event.base_price, code) for code in sorted(codes, key=seat_sort_key)
        }
        return event, pricing, prices

    def _broadcast(self, message_type: str, event_id: int, seats: list[str]) -> None:
        self.subject.notify(event_id, {"type": message_type, "event_id": event_id, "seats": seats})
