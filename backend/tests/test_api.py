"""Uçtan uca API testleri (Facade, Repository, WebSocket)."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

from tests.conftest import login

CARD = {"card_holder": "Ayşe Yılmaz", "card_number": "4242 4242 4242 4242", "expiry": "12/99", "cvv": "123"}


def booking_body(event_id, seats, **card_overrides):
    return {"event_id": event_id, "seat_codes": seats, "payment": {**CARD, **card_overrides}}


def first_event(client):
    return client.get("/api/events").json()[0]


def test_seed_creates_six_events_and_five_bookings(client, demo, admin):
    assert len(client.get("/api/events").json()) == 6
    assert len(client.get("/api/bookings/me", headers=demo).json()) == 5
    stats = client.get("/api/admin/stats", headers=admin).json()
    assert stats["tickets_sold"] == 12
    assert stats["total_revenue"] == sum(e["revenue"] for e in stats["events"]) > 0
    assert sum(d["tickets"] for d in stats["daily"]) == 12


def test_register_login_and_role_protection(client, demo):
    new_user = {"username": "Ayse", "full_name": "Ayşe Yılmaz", "password": "gizli123"}
    assert client.post("/api/auth/register", json=new_user).status_code == 201
    assert client.post("/api/auth/register", json=new_user).status_code == 409
    headers = login(client, "ayse", "gizli123")
    assert client.get("/api/auth/me", headers=headers).json()["role"] == "customer"
    assert client.get("/api/admin/stats", headers=demo).status_code == 403
    assert client.get("/api/admin/stats").status_code == 401
    bad = client.post("/api/auth/login", json={"username": "demo", "password": "yanlis"})
    assert bad.status_code == 401
    forged = {"Authorization": "Bearer abc.def"}
    assert client.get("/api/auth/me", headers=forged).status_code == 401


def test_booking_flow_cancel_and_double_sale_protection(client, demo):
    event = first_event(client)
    quote = client.post("/api/bookings/quote", json={"event_id": event["id"], "seat_codes": ["a1", "A2"]},
                        headers=demo).json()
    created = client.post("/api/bookings", json=booking_body(event["id"], ["A1", "A2"]), headers=demo)
    assert created.status_code == 201, created.text
    booking = created.json()
    assert booking["total_price"] == quote["total_price"]
    assert booking["card_last4"] == "4242"
    assert [t["seat_code"] for t in booking["tickets"]] == ["A1", "A2"]
    assert booking["tickets"][0]["qr_code"].startswith("data:image/png;base64,")

    again = client.post("/api/bookings", json=booking_body(event["id"], ["A2", "A3"]), headers=demo)
    assert again.status_code == 409
    seats = {s["code"]: s["occupied"] for s in client.get(f"/api/events/{event['id']}/seats").json()["seats"]}
    assert seats["A1"] and not seats["A3"] and len(seats) == 60

    cancelled = client.post(f"/api/bookings/{booking['id']}/cancel", headers=demo).json()
    assert cancelled["status"] == "cancelled" and cancelled["seats"] == ["A1", "A2"]
    assert client.post("/api/bookings", json=booking_body(event["id"], ["A1"]), headers=demo).status_code == 201


def test_invalid_requests_are_rejected(client, demo):
    event_id = first_event(client)["id"]

    def post(seats, **card):
        return client.post("/api/bookings", json=booking_body(event_id, seats, **card), headers=demo).status_code

    assert post(["Z9"]) == 422
    assert post(["A1", "a1"]) == 422
    assert post([f"A{n}" for n in range(1, 8)]) == 422
    assert post(["A1"], card_number="4000000000000002") == 402
    assert post(["A1"], expiry="01/20") == 402
    assert post(["A1"]) == 201  # reddedilen ödemeler koltuğu bloke etmez


def test_database_constraint_blocks_concurrent_sale(client, demo):
    event_id = first_event(client)["id"]
    with ThreadPoolExecutor(max_workers=8) as pool:
        codes = list(pool.map(
            lambda _: client.post("/api/bookings", json=booking_body(event_id, ["F1"]), headers=demo).status_code,
            range(8),
        ))
    assert sorted(codes) == [201] + [409] * 7


def test_websocket_receives_live_updates(client, demo):
    event_id = first_event(client)["id"]
    with client.websocket_connect(f"/ws/events/{event_id}/seats") as socket:
        assert socket.receive_json()["type"] == "snapshot"
        booking = client.post("/api/bookings", json=booking_body(event_id, ["F9"]), headers=demo).json()
        assert socket.receive_json() == {"type": "seats_sold", "event_id": event_id, "seats": ["F9"]}
        client.post(f"/api/bookings/{booking['id']}/cancel", headers=demo)
        assert socket.receive_json()["type"] == "seats_released"


def test_websocket_disconnect_detaches_observer(client):
    from app.patterns.observer import seat_subject

    event_id = first_event(client)["id"]
    for _ in range(30):
        with client.websocket_connect(f"/ws/events/{event_id}/seats") as socket:
            socket.receive_json()
    assert seat_subject.observer_count(event_id) == 0


def test_smart_seat_suggestion(client):
    event_id = client.get("/api/events").json()[2]["id"]  # boş salon
    url = f"/api/events/{event_id}/seat-suggestion"
    center = client.post(url, json={"count": 3, "strategy": "optimal_center"}).json()
    economic = client.post(url, json={"count": 3, "strategy": "economic"}).json()
    assert center["adjacent"] and economic["adjacent"]
    assert economic["total_price"] < center["total_price"]


def test_recommendations_follow_query(client, demo):
    result = client.post("/api/recommendations", json={"query": "çocuklar için bir film"}, headers=demo).json()
    assert len(result) == 3
    assert result[0]["event"]["title"] == "Minik Kaptan"
    assert "Ailece izlemeye uygun" in result[0]["reasons"]


def test_admin_event_crud(client, admin):
    payload = {
        "title": "Yeni Oyun", "category": "theatre", "genre": "Komedi",
        "description": "Test amaçlı eklenen bir tiyatro oyunu.", "venue": "Küçük Sahne",
        "starts_at": (datetime.now() + timedelta(days=9)).isoformat(), "duration_min": 90,
        "base_price": 150, "tags": ["komedi"],
    }
    created = client.post("/api/admin/events", json=payload, headers=admin)
    assert created.status_code == 201, created.text
    event_id = created.json()["id"]
    updated = client.put(f"/api/admin/events/{event_id}", json={**payload, "title": "Güncel Oyun"},
                         headers=admin)
    assert updated.json()["title"] == "Güncel Oyun"
    assert client.delete(f"/api/admin/events/{event_id}", headers=admin).json()["message"] == "Etkinlik silindi."
    assert client.get(f"/api/events/{event_id}").status_code == 404

    sold_id = first_event(client)["id"]
    client.delete(f"/api/admin/events/{sold_id}", headers=admin)
    assert client.get(f"/api/events/{sold_id}").json()["is_active"] is False


def test_check_in_only_once(client, demo, admin):
    booking = client.get("/api/bookings/me", headers=demo).json()[0]
    code = booking["tickets"][0]["ticket_code"]
    first = client.post("/api/admin/check-in", json={"code": f"PERDEAI:{code}"}, headers=admin)
    assert first.status_code == 200, first.text
    assert client.post("/api/admin/check-in", json={"code": code}, headers=admin).status_code == 409
    assert client.post("/api/admin/check-in", json={"code": "SNM-YOKBOYLE"}, headers=admin).status_code == 404
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=demo).status_code == 409


def test_past_demo_dates_are_rolled_forward(client):
    from app.core.database import DatabaseManager
    from app.models.entities import Event
    from app.seed import refresh_demo_dates

    with DatabaseManager().session() as session:
        event = session.get(Event, 1)
        original = event.starts_at - timedelta(weeks=10)
        event.starts_at = original
        session.add(event)
        session.commit()
        refresh_demo_dates(session)
        moved = session.get(Event, 1).starts_at
    assert moved > datetime.now() and moved.weekday() == original.weekday()
