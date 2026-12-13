"""Canlı koltuk haritası: ws://.../ws/events/{event_id}/seats"""
import asyncio
from collections.abc import Awaitable, Callable

import anyio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.database import DatabaseManager
from app.patterns.observer import WebSocketObserver, seat_subject
from app.repositories.event_repository import EventRepository
from app.repositories.ticket_repository import TicketRepository

router = APIRouter()


def _occupied_snapshot(event_id: int) -> list[str] | None:
    with DatabaseManager().session() as session:
        if EventRepository(session).get(event_id) is None:
            return None
        return sorted(TicketRepository(session).occupied_seats(event_id))


async def _forward(websocket: WebSocket, observer: WebSocketObserver) -> None:
    while True:
        await websocket.send_json(await observer.queue.get())


async def _drain_client(websocket: WebSocket) -> None:
    """İstemciden gelen kalp atışlarını okur; bağlantı kopunca hata fırlatır."""
    while True:
        await websocket.receive_text()


async def _serve_until_disconnect(websocket: WebSocket, observer: WebSocketObserver) -> None:
    """Gönderme ve dinleme görevlerini birlikte yürütür; biri bitince diğeri iptal edilir."""
    async with anyio.create_task_group() as group:

        async def run(job: Callable[[], Awaitable[None]]) -> None:
            try:
                await job()
            except WebSocketDisconnect:
                pass
            group.cancel_scope.cancel()

        group.start_soon(run, lambda: _forward(websocket, observer))
        group.start_soon(run, lambda: _drain_client(websocket))


@router.websocket("/ws/events/{event_id}/seats")
async def seat_updates(websocket: WebSocket, event_id: int) -> None:
    await websocket.accept()
    observer = WebSocketObserver(asyncio.get_running_loop())
    # Önce abone ol, sonra anlık görüntüyü oku: arada satılan koltuk kaçmaz.
    seat_subject.attach(event_id, observer)
    try:
        occupied = await anyio.to_thread.run_sync(_occupied_snapshot, event_id)
        if occupied is None:
            await websocket.close(code=4404, reason="Etkinlik bulunamadı")
            return
        await websocket.send_json({"type": "snapshot", "event_id": event_id, "seats": occupied})
        await _serve_until_disconnect(websocket, observer)
    except WebSocketDisconnect:
        pass
    finally:
        seat_subject.detach(event_id, observer)
