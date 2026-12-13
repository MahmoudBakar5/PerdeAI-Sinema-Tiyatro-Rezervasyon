from sqlalchemy import func
from sqlmodel import select

from app.models.entities import Ticket
from app.repositories.base import BaseRepository


class TicketRepository(BaseRepository[Ticket]):
    model = Ticket

    def occupied_seats(self, event_id: int) -> set[str]:
        statement = select(Ticket.seat_code).where(Ticket.event_id == event_id)
        return set(self.session.exec(statement).all())

    def sold_count_by_event(self) -> dict[int, int]:
        statement = select(Ticket.event_id, func.count()).group_by(Ticket.event_id)
        return {event_id: count for event_id, count in self.session.exec(statement).all()}

    def list_for_booking(self, booking_id: int) -> list[Ticket]:
        statement = select(Ticket).where(Ticket.booking_id == booking_id)
        return list(self.session.exec(statement).all())

    def find_by_code(self, ticket_code: str) -> Ticket | None:
        statement = select(Ticket).where(Ticket.ticket_code == ticket_code)
        return self.session.exec(statement).first()
