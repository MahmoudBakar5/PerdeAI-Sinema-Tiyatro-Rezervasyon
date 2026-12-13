"""Beş tasarım deseninin birim testleri."""
import base64
import threading
from datetime import datetime

from app.core.database import DatabaseManager
from app.patterns.observer import SeatObserver, SeatSubject
from app.patterns.pricing_strategy import (
    MatineePricing,
    StandardPricing,
    WeekendPricing,
    select_pricing_strategy,
)
from app.patterns.seat_selection_strategy import SEAT_STRATEGIES
from app.patterns.ticket_factory import CinemaTicket, TheatreTicket, TicketFactory
from app.services.recommendation_service import parse_intent


def test_singleton_returns_one_instance_across_threads(tmp_path):
    DatabaseManager.reset_instance()
    instances = []
    threads = [
        threading.Thread(target=lambda: instances.append(DatabaseManager(tmp_path / "s.db")))
        for _ in range(20)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert len(set(map(id, instances))) == 1
    DatabaseManager.reset_instance()


def test_pricing_strategy_selection_and_prices():
    assert isinstance(select_pricing_strategy(datetime(2026, 12, 12, 20)), WeekendPricing)
    assert isinstance(select_pricing_strategy(datetime(2026, 12, 14, 13)), MatineePricing)
    assert isinstance(select_pricing_strategy(datetime(2026, 12, 14, 20)), StandardPricing)
    assert StandardPricing().price_for(200, "D5") == 250
    assert StandardPricing().price_for(200, "A1") == 170
    assert WeekendPricing().price_for(200, "E1") == 240


def price_of(code: str) -> int:
    return StandardPricing().price_for(200, code)


def test_seat_strategies_pick_different_seats():
    center = SEAT_STRATEGIES["optimal_center"].select(set(), 2, price_of)
    economic = SEAT_STRATEGIES["economic"].select(set(), 2, price_of)
    assert center.seats == ["D5", "D6"] and center.adjacent
    assert economic.seats == ["B5", "B6"] and economic.adjacent


def test_seat_strategy_falls_back_when_no_adjacent_block():
    occupied = {f"{row}{n}" for row in "ABCDEF" for n in range(1, 11) if n % 2 == 0}
    suggestion = SEAT_STRATEGIES["optimal_center"].select(occupied, 2, price_of)
    assert len(suggestion.seats) == 2 and not suggestion.adjacent
    assert not occupied.intersection(suggestion.seats)


def test_ticket_factory_creates_category_specific_tickets_with_png_qr():
    cinema = TicketFactory.for_category("cinema").issue("A1", 100)
    theatre = TicketFactory.for_category("theatre").issue("A1", 100)
    assert isinstance(cinema, CinemaTicket) and cinema.ticket_code.startswith("SNM-")
    assert isinstance(theatre, TheatreTicket) and theatre.ticket_code.startswith("TYT-")
    header, encoded = cinema.qr_code.split(",", 1)
    assert header == "data:image/png;base64"
    assert base64.b64decode(encoded).startswith(b"\x89PNG")


def test_observer_attach_notify_detach():
    class Recorder(SeatObserver):
        def __init__(self):
            self.messages = []

        def update(self, message):
            self.messages.append(message)

    subject, first, other_event = SeatSubject(), Recorder(), Recorder()
    subject.attach(1, first)
    subject.attach(2, other_event)
    subject.notify(1, {"seats": ["A1"]})
    subject.detach(1, first)
    subject.notify(1, {"seats": ["A2"]})
    assert first.messages == [{"seats": ["A1"]}]
    assert other_event.messages == []


def test_turkish_intent_parsing():
    intent = parse_intent("Hafta sonu UCUZ bir TİYATRO komedisi, gerilim olmasın")
    assert intent.category == "theatre"
    assert "comedy" in intent.wanted and "thriller" in intent.unwanted
    assert intent.cheap and intent.weekend
    assert "romance" not in parse_intent("asker filmi").wanted
