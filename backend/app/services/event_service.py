"""Etkinlik listeleme, koltuk haritası ve akıllı koltuk önerisi."""
from datetime import datetime

from sqlmodel import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.domain import seat_layout
from app.models.entities import Event
from app.patterns.pricing_strategy import select_pricing_strategy
from app.patterns.seat_selection_strategy import SEAT_STRATEGIES
from app.repositories.event_repository import EventRepository
from app.repositories.ticket_repository import TicketRepository
from app.schemas.dto import EventResponse, SeatMapResponse, SeatResponse, SeatSuggestionResponse


def split_tags(tags: str) -> list[str]:
    return [tag for tag in tags.split(",") if tag]


def to_event_response(event: Event, sold: int) -> EventResponse:
    pricing = select_pricing_strategy(event.starts_at)
    cheapest = min(pricing.price_for(event.base_price, code) for code in seat_layout.all_seat_codes())
    return EventResponse(
        **event.model_dump(exclude={"tags", "is_demo"}),
        tags=split_tags(event.tags),
        price_from=cheapest,
        pricing_name=pricing.name,
        sold_seats=sold,
        available_seats=seat_layout.TOTAL_SEATS - sold,
    )


class EventService:
    def __init__(self, session: Session) -> None:
        self.events = EventRepository(session)
        self.tickets = TicketRepository(session)

    def list_upcoming(self, category: str | None = None) -> list[EventResponse]:
        sold = self.tickets.sold_count_by_event()
        return [to_event_response(e, sold.get(e.id, 0)) for e in self.events.list_upcoming(category)]

    def require_event(self, event_id: int) -> Event:
        event = self.events.get(event_id)
        if event is None:
            raise NotFoundError("Etkinlik bulunamadı.")
        return event

    def require_bookable(self, event_id: int) -> Event:
        event = self.require_event(event_id)
        if not event.is_active:
            raise ConflictError("Bu etkinlik satışa kapalı.")
        if event.starts_at <= datetime.now():
            raise ConflictError("Bu seans başlamış; bilet satışı yapılamaz.")
        return event

    def get_event(self, event_id: int) -> EventResponse:
        event = self.require_event(event_id)
        return to_event_response(event, len(self.tickets.occupied_seats(event_id)))

    def seat_map(self, event_id: int) -> SeatMapResponse:
        event = self.require_event(event_id)
        pricing = select_pricing_strategy(event.starts_at)
        occupied = self.tickets.occupied_seats(event_id)
        seats = [
            SeatResponse(
                code=code,
                row=code[0],
                number=int(code[1:]),
                zone=seat_layout.zone_of(code),
                zone_label=seat_layout.ZONE_LABELS[seat_layout.zone_of(code)],
                price=pricing.price_for(event.base_price, code),
                occupied=code in occupied,
            )
            for code in seat_layout.all_seat_codes()
        ]
        return SeatMapResponse(
            event_id=event_id,
            rows=len(seat_layout.ROWS),
            seats_per_row=seat_layout.SEATS_PER_ROW,
            pricing_name=pricing.name,
            seats=seats,
        )

    def suggest_seats(self, event_id: int, count: int, strategy_key: str) -> SeatSuggestionResponse:
        event = self.require_bookable(event_id)
        pricing = select_pricing_strategy(event.starts_at)

        def price_of(code: str) -> int:
            return pricing.price_for(event.base_price, code)

        strategy = SEAT_STRATEGIES[strategy_key]
        suggestion = strategy.select(self.tickets.occupied_seats(event_id), count, price_of)
        if not suggestion.seats:
            raise ConflictError("Bu seansta yeterli boş koltuk yok.")
        return SeatSuggestionResponse(
            strategy=strategy.key,
            strategy_label=strategy.label,
            seats=suggestion.seats,
            adjacent=suggestion.adjacent,
            total_price=sum(price_of(code) for code in suggestion.seats),
        )
