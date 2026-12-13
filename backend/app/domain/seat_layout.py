"""Salon düzeni: 6 sıra (A-F) x 10 koltuk. Koltukla ilgili tek doğruluk kaynağı."""
from app.core.exceptions import ValidationError

ROWS = "ABCDEF"
SEATS_PER_ROW = 10
TOTAL_SEATS = len(ROWS) * SEATS_PER_ROW

ZONE_BY_ROW = {"A": "economy", "B": "economy", "C": "vip", "D": "vip", "E": "standard", "F": "standard"}
ZONE_LABELS = {"economy": "Ekonomik", "vip": "VIP", "standard": "Standart"}


def seat_code(row: str, number: int) -> str:
    return f"{row}{number}"


def all_seat_codes() -> list[str]:
    return [seat_code(row, number) for row in ROWS for number in range(1, SEATS_PER_ROW + 1)]


_VALID_CODES = frozenset(all_seat_codes())


def normalize_seat_code(code: str) -> str:
    normalized = code.strip().upper()
    if normalized not in _VALID_CODES:
        raise ValidationError(f"Geçersiz koltuk kodu: {code}")
    return normalized


def zone_of(code: str) -> str:
    return ZONE_BY_ROW[code[0]]


def seat_sort_key(code: str) -> tuple[str, int]:
    return code[0], int(code[1:])
