"""Strategy deseni: seansın zamanına göre değişen fiyatlandırma algoritmaları."""
import math
from abc import ABC, abstractmethod
from datetime import datetime

from app.domain.seat_layout import zone_of

ZONE_MULTIPLIERS = {"economy": 0.85, "standard": 1.0, "vip": 1.25}


class PricingStrategy(ABC):
    name: str

    @property
    @abstractmethod
    def time_multiplier(self) -> float:
        """Seans zamanına uygulanan katsayı."""

    def price_for(self, base_price: int, seat_code: str) -> int:
        raw = base_price * ZONE_MULTIPLIERS[zone_of(seat_code)] * self.time_multiplier
        return math.floor(raw + 0.5)


class StandardPricing(PricingStrategy):
    name = "Standart Tarife"
    time_multiplier = 1.0


class WeekendPricing(PricingStrategy):
    name = "Hafta Sonu Tarifesi"
    time_multiplier = 1.20


class MatineePricing(PricingStrategy):
    name = "Gündüz (Matine) İndirimi"
    time_multiplier = 0.80


def select_pricing_strategy(starts_at: datetime) -> PricingStrategy:
    if starts_at.weekday() >= 5:
        return WeekendPricing()
    if starts_at.hour < 17:
        return MatineePricing()
    return StandardPricing()
