"""Yönetici işlemleri: etkinlik CRUD, istatistik ve bilet girişi (check-in)."""
from collections import defaultdict
from datetime import datetime, timedelta

from sqlalchemy import update
from sqlmodel import Session, col, select

from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.domain.seat_layout import TOTAL_SEATS
from app.models.entities import Booking, Event, Ticket, User
from app.patterns.ticket_factory import QR_PREFIX
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.repositories.ticket_repository import TicketRepository
from app.schemas.dto import (
    BookingResponse,
    CategoryStat,
    CheckInResponse,
    DailyStat,
    EventInput,
    EventResponse,
    EventStat,
    StatsResponse,
)
from app.services.booking_mapper import to_booking_response
from app.services.event_service import to_event_response


class AdminService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.events = EventRepository(session)
        self.bookings = BookingRepository(session)
        self.tickets = TicketRepository(session)

    # --- Etkinlik CRUD ---
    def list_events(self) -> list[EventResponse]:
        sold = self.tickets.sold_count_by_event()
        return [to_event_response(e, sold.get(e.id, 0)) for e in self.events.list_ordered()]

    def create_event(self, data: EventInput) -> EventResponse:
        self._require_future(data.starts_at)
        event = self.events.add(Event(**self._values(data)))
        self.session.commit()
        return to_event_response(event, 0)

    def update_event(self, event_id: int, data: EventInput) -> EventResponse:
        event = self._require_event(event_id)
        sold = len(self.tickets.occupied_seats(event_id))
        if data.starts_at != event.starts_at:
            self._require_future(data.starts_at)
        if sold and data.category != event.category:
            raise ConflictError("Bileti satılmış bir etkinliğin kategorisi değiştirilemez.")
        for name, value in self._values(data).items():
            setattr(event, name, value)
        event.is_demo = False  # yöneticinin düzenlediği kayıt artık örnek veri sayılmaz
        self.session.add(event)
        self.session.commit()
        return to_event_response(event, sold)

    def delete_event(self, event_id: int) -> str:
        """Satış geçmişi olan etkinlik silinmez, satışa kapatılır."""
        event = self._require_event(event_id)
        if self.bookings.exists_for_event(event_id):
            event.is_active = False
            self.session.add(event)
            message = "Etkinliğin rezervasyon geçmişi olduğu için silinmedi, satışa kapatıldı."
        else:
            self.events.delete(event)
            message = "Etkinlik silindi."
        self.session.commit()
        return message

    # --- Rezervasyon ve giriş ---
    def list_bookings(self) -> list[BookingResponse]:
        return [to_booking_response(self.session, b, with_qr=False) for b in self.bookings.list_recent()]

    def check_in(self, raw_code: str) -> CheckInResponse:
        code = raw_code.upper().removeprefix(QR_PREFIX)
        ticket = self.tickets.find_by_code(code)
        if ticket is None:
            raise NotFoundError("Geçersiz bilet: kod bulunamadı veya rezervasyon iptal edilmiş.")

        # Koşullu güncelleme: aynı bilet iki kapıda aynı anda okutulsa da tek giriş olur.
        now = datetime.now()
        result = self.session.exec(
            update(Ticket)
            .where(col(Ticket.id) == ticket.id, col(Ticket.checked_in_at).is_(None))
            .values(checked_in_at=now)
        )
        if result.rowcount != 1:
            self.session.rollback()
            raise ConflictError("Bu bilet ile daha önce giriş yapılmış.")
        self.session.commit()

        booking = self.bookings.get(ticket.booking_id)
        return CheckInResponse(
            message="Giriş onaylandı. İyi seyirler!",
            ticket_code=ticket.ticket_code,
            seat_code=ticket.seat_code,
            event_title=self.events.get(ticket.event_id).title,
            customer_name=self.session.get(User, booking.user_id).full_name,
            checked_in_at=now,
        )

    # --- İstatistik ---
    def stats(self) -> StatsResponse:
        events = self.events.list_ordered()
        tickets = self.tickets.list_all()
        booking_dates = dict(self.session.exec(select(Booking.id, Booking.created_at)).all())
        category_of = {e.id: e.category for e in events}

        sold: defaultdict[int, int] = defaultdict(int)
        revenue: defaultdict[int, int] = defaultdict(int)
        categories = {name: [0, 0] for name in ("cinema", "theatre")}
        today = datetime.now().date()
        daily = {today - timedelta(days=offset): [0, 0] for offset in range(6, -1, -1)}

        for ticket in tickets:
            sold[ticket.event_id] += 1
            revenue[ticket.event_id] += ticket.price
            buckets = [categories[category_of[ticket.event_id]]]
            day = booking_dates[ticket.booking_id].date()
            if day in daily:
                buckets.append(daily[day])
            for bucket in buckets:
                bucket[0] += 1
                bucket[1] += ticket.price

        customers = self.session.exec(select(User.id).where(User.role == "customer")).all()
        return StatsResponse(
            total_revenue=sum(revenue.values()),
            tickets_sold=len(tickets),
            checked_in=sum(1 for t in tickets if t.checked_in_at),
            active_events=len(self.events.list_upcoming()),
            customers=len(customers),
            events=[
                EventStat(
                    event_id=e.id,
                    title=e.title,
                    sold=sold[e.id],
                    occupancy=round(sold[e.id] * 100 / TOTAL_SEATS, 1),
                    revenue=revenue[e.id],
                )
                for e in events
            ],
            categories=[CategoryStat(category=k, tickets=v[0], revenue=v[1]) for k, v in categories.items()],
            daily=[DailyStat(date=k.isoformat(), tickets=v[0], revenue=v[1]) for k, v in daily.items()],
        )

    # --- Yardımcılar ---
    def _require_event(self, event_id: int) -> Event:
        event = self.events.get(event_id)
        if event is None:
            raise NotFoundError("Etkinlik bulunamadı.")
        return event

    @staticmethod
    def _require_future(starts_at: datetime) -> None:
        if starts_at <= datetime.now():
            raise ValidationError("Seans tarihi gelecekte olmalıdır.")

    @staticmethod
    def _values(data: EventInput) -> dict:
        values = data.model_dump()
        values["tags"] = ",".join(tag.strip() for tag in data.tags if tag.strip())
        return values
