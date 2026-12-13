from datetime import datetime

from sqlmodel import col, select

from app.models.entities import Event
from app.repositories.base import BaseRepository


class EventRepository(BaseRepository[Event]):
    model = Event

    def list_upcoming(self, category: str | None = None) -> list[Event]:
        statement = select(Event).where(col(Event.is_active), Event.starts_at > datetime.now())
        if category:
            statement = statement.where(Event.category == category)
        return list(self.session.exec(statement.order_by(col(Event.starts_at))).all())

    def list_ordered(self) -> list[Event]:
        return list(self.session.exec(select(Event).order_by(col(Event.starts_at))).all())
