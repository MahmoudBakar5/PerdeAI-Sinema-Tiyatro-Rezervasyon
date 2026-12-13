"""Factory Method deseni: etkinlik türüne göre bilet ve QR kod üretimi."""
import base64
import io
import secrets
from abc import ABC, abstractmethod
from dataclasses import dataclass

import qrcode

QR_PREFIX = "PERDEAI:"
_CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # karışan karakterler (0/O, 1/I) yok


def random_code(length: int) -> str:
    return "".join(secrets.choice(_CODE_ALPHABET) for _ in range(length))


def make_qr_data_uri(payload: str) -> str:
    buffer = io.BytesIO()
    qrcode.make(payload, box_size=8, border=2).save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


@dataclass(frozen=True)
class IssuedTicket(ABC):
    """Fabrikanın ürettiği ürün."""

    ticket_code: str
    seat_code: str
    price: int

    type_label: str = ""
    entry_note: str = ""

    @property
    def qr_payload(self) -> str:
        return QR_PREFIX + self.ticket_code

    @property
    def qr_code(self) -> str:
        return make_qr_data_uri(self.qr_payload)


@dataclass(frozen=True)
class CinemaTicket(IssuedTicket):
    type_label: str = "Sinema Bileti"
    entry_note: str = "Seanstan 15 dakika önce salonda olun. Reklamlar sırasında giriş yapılabilir."


@dataclass(frozen=True)
class TheatreTicket(IssuedTicket):
    type_label: str = "Tiyatro Bileti"
    entry_note: str = "Oyun başladıktan sonra salona seyirci alınmaz. 20 dakika önce fuayede olun."


class TicketFactory(ABC):
    """Soyut yaratıcı. Alt sınıflar hangi bilet sınıfının üretileceğine karar verir."""

    code_prefix: str

    @abstractmethod
    def create_ticket(self, ticket_code: str, seat_code: str, price: int) -> IssuedTicket:
        """Fabrika metodu."""

    def issue(self, seat_code: str, price: int) -> IssuedTicket:
        """Yeni ve benzersiz kodlu bir bilet üretir."""
        return self.create_ticket(f"{self.code_prefix}-{random_code(10)}", seat_code, price)

    @staticmethod
    def for_category(category: str) -> "TicketFactory":
        try:
            return _FACTORIES[category]
        except KeyError:
            raise ValueError(f"Bilinmeyen etkinlik kategorisi: {category}") from None


class CinemaTicketFactory(TicketFactory):
    code_prefix = "SNM"

    def create_ticket(self, ticket_code: str, seat_code: str, price: int) -> IssuedTicket:
        return CinemaTicket(ticket_code, seat_code, price)


class TheatreTicketFactory(TicketFactory):
    code_prefix = "TYT"

    def create_ticket(self, ticket_code: str, seat_code: str, price: int) -> IssuedTicket:
        return TheatreTicket(ticket_code, seat_code, price)


_FACTORIES: dict[str, TicketFactory] = {
    "cinema": CinemaTicketFactory(),
    "theatre": TheatreTicketFactory(),
}
