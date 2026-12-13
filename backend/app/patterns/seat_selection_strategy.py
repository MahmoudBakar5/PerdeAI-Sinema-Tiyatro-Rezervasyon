"""Strategy deseni: akıllı koltuk seçim algoritmaları."""
import math
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass

from app.domain.seat_layout import ROWS, SEATS_PER_ROW, seat_code

PriceOf = Callable[[str], int]

IDEAL_ROW_INDEX = ROWS.index("D")
IDEAL_SEAT_NUMBER = (SEATS_PER_ROW + 1) / 2


def distance_from_center(code: str) -> float:
    """Koltuğun ideal izleme noktasına uzaklığı (sıra farkı daha ağırlıklıdır)."""
    row_gap = (ROWS.index(code[0]) - IDEAL_ROW_INDEX) * 1.5
    seat_gap = int(code[1:]) - IDEAL_SEAT_NUMBER
    return math.hypot(row_gap, seat_gap)


@dataclass(frozen=True)
class SeatSuggestion:
    seats: list[str]
    adjacent: bool


class SeatSelectionStrategy(ABC):
    key: str
    label: str

    @abstractmethod
    def score(self, seats: list[str], price_of: PriceOf) -> tuple[float, ...]:
        """Küçük puan daha iyi seçimdir."""

    def select(self, occupied: set[str], count: int, price_of: PriceOf) -> SeatSuggestion:
        """Önce yan yana blok arar; yoksa en iyi tekil koltukları önerir."""
        blocks = list(self._adjacent_blocks(occupied, count))
        if blocks:
            best = min(blocks, key=lambda block: self.score(block, price_of))
            return SeatSuggestion(seats=best, adjacent=True)

        free = [
            seat_code(row, n)
            for row in ROWS
            for n in range(1, SEATS_PER_ROW + 1)
            if seat_code(row, n) not in occupied
        ]
        free.sort(key=lambda code: self.score([code], price_of))
        return SeatSuggestion(seats=free[:count] if len(free) >= count else [], adjacent=False)

    @staticmethod
    def _adjacent_blocks(occupied: set[str], count: int):
        for row in ROWS:
            for start in range(1, SEATS_PER_ROW - count + 2):
                block = [seat_code(row, n) for n in range(start, start + count)]
                if not occupied.intersection(block):
                    yield block


class OptimalCenterStrategy(SeatSelectionStrategy):
    key = "optimal_center"
    label = "En İyi Görüş (Merkez)"

    def score(self, seats: list[str], price_of: PriceOf) -> tuple[float, ...]:
        return (sum(distance_from_center(s) for s in seats),)


class EconomicStrategy(SeatSelectionStrategy):
    key = "economic"
    label = "En Ekonomik"

    def score(self, seats: list[str], price_of: PriceOf) -> tuple[float, ...]:
        # Eşit fiyatta merkeze yakın olan tercih edilir.
        return (sum(price_of(s) for s in seats), sum(distance_from_center(s) for s in seats))


SEAT_STRATEGIES: dict[str, SeatSelectionStrategy] = {
    strategy.key: strategy for strategy in (OptimalCenterStrategy(), EconomicStrategy())
}
