from fastapi import APIRouter, Depends

from app.api.deps import SessionDep, require_admin
from app.schemas.dto import (
    BookingResponse,
    CheckInRequest,
    CheckInResponse,
    EventInput,
    EventResponse,
    StatsResponse,
)
from app.services.admin_service import AdminService

router = APIRouter(prefix="/api/admin", tags=["Yönetim"], dependencies=[Depends(require_admin)])


@router.get("/stats", response_model=StatsResponse)
def stats(session: SessionDep):
    return AdminService(session).stats()


@router.get("/events", response_model=list[EventResponse])
def list_events(session: SessionDep):
    return AdminService(session).list_events()


@router.post("/events", response_model=EventResponse, status_code=201)
def create_event(body: EventInput, session: SessionDep):
    return AdminService(session).create_event(body)


@router.put("/events/{event_id}", response_model=EventResponse)
def update_event(event_id: int, body: EventInput, session: SessionDep):
    return AdminService(session).update_event(event_id, body)


@router.delete("/events/{event_id}")
def delete_event(event_id: int, session: SessionDep) -> dict[str, str]:
    return {"message": AdminService(session).delete_event(event_id)}


@router.get("/bookings", response_model=list[BookingResponse])
def list_bookings(session: SessionDep):
    return AdminService(session).list_bookings()


@router.post("/check-in", response_model=CheckInResponse)
def check_in(body: CheckInRequest, session: SessionDep):
    return AdminService(session).check_in(body.code)
