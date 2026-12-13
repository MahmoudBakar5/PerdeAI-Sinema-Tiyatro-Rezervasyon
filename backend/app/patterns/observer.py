"""Observer deseni: koltuk durumu değiştiğinde bağlı istemcileri bilgilendirir."""
import asyncio
import threading
from abc import ABC, abstractmethod
from collections import defaultdict


class SeatObserver(ABC):
    @abstractmethod
    def update(self, message: dict) -> None:
        """Konu (subject) tarafından çağrılır."""


class SeatSubject:
    """Etkinlik bazında gözlemci listesi tutar. İş parçacığı güvenlidir."""

    def __init__(self) -> None:
        self._observers: defaultdict[int, set[SeatObserver]] = defaultdict(set)
        self._lock = threading.Lock()

    def attach(self, event_id: int, observer: SeatObserver) -> None:
        with self._lock:
            self._observers[event_id].add(observer)

    def detach(self, event_id: int, observer: SeatObserver) -> None:
        with self._lock:
            self._observers[event_id].discard(observer)
            if not self._observers[event_id]:
                del self._observers[event_id]

    def observer_count(self, event_id: int) -> int:
        with self._lock:
            return len(self._observers.get(event_id, ()))

    def notify(self, event_id: int, message: dict) -> None:
        with self._lock:
            observers = list(self._observers.get(event_id, ()))
        for observer in observers:
            try:
                observer.update(message)
            except RuntimeError:
                # Olay döngüsü kapanmış bir istemci diğerlerini engellememeli.
                self.detach(event_id, observer)


class WebSocketObserver(SeatObserver):
    """Mesajları WebSocket'in olay döngüsündeki kuyruğa güvenle aktarır.

    Rezervasyon istekleri iş parçacığı havuzunda çalıştığı için soketi doğrudan
    çağırmak yerine `call_soon_threadsafe` kullanılır.
    """

    def __init__(self, loop: asyncio.AbstractEventLoop) -> None:
        self._loop = loop
        self.queue: asyncio.Queue[dict] = asyncio.Queue()

    def update(self, message: dict) -> None:
        self._loop.call_soon_threadsafe(self.queue.put_nowait, message)


seat_subject = SeatSubject()
