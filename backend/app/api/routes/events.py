from fastapi import APIRouter

from app.api.deps import SessionDep
from app.schemas.dto import (
    Category,
    EventResponse,
    SeatMapResponse,
    SeatSuggestionRequest,
    SeatSuggestionResponse,
)
from app.services.event_service import EventService

router = APIRouter(prefix="/api/events", tags=["Etkinlikler"])


@router.get("", response_model=list[EventResponse])
def list_events(session: SessionDep, category: Category | None = None):
    return EventService(session).list_upcoming(category)


@router.get("/{event_id}", response_model=EventResponse)
def get_event(event_id: int, session: SessionDep):
    return EventService(session).get_event(event_id)


@router.get("/{event_id}/seats", response_model=SeatMapResponse)
def seat_map(event_id: int, session: SessionDep):
    return EventService(session).seat_map(event_id)


@router.post("/{event_id}/seat-suggestion", response_model=SeatSuggestionResponse)
def suggest_seats(event_id: int, body: SeatSuggestionRequest, session: SessionDep):
    return EventService(session).suggest_seats(event_id, body.count, body.strategy)
