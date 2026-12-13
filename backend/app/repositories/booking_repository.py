from sqlmodel import col, select

from app.models.entities import Booking, Ticket
from app.repositories.base import BaseRepository


class BookingRepository(BaseRepository[Booking]):
    model = Booking

    def list_for_user(self, user_id: int) -> list[Booking]:
        statement = select(Booking).where(Booking.user_id == user_id)
        return list(self.session.exec(statement.order_by(col(Booking.created_at).desc())).all())

    def list_recent(self) -> list[Booking]:
        statement = select(Booking).order_by(col(Booking.created_at).desc())
        return list(self.session.exec(statement).all())

    def exists_for_event(self, event_id: int) -> bool:
        statement = select(Booking.id).where(Booking.event_id == event_id)
        return self.session.exec(statement).first() is not None
