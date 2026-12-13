"""Simüle edilmiş ödeme geçidi. Gerçek para çekilmez, kart bilgisi saklanmaz."""
from dataclasses import dataclass
from datetime import datetime

from app.core.exceptions import PaymentError
from app.patterns.ticket_factory import random_code
from app.schemas.dto import PaymentInfo

DECLINED_TEST_CARD = "4000000000000002"


@dataclass(frozen=True)
class PaymentResult:
    reference: str
    card_last4: str


class PaymentGateway:
    def charge(self, payment: PaymentInfo, amount: int) -> PaymentResult:
        number = payment.card_number.replace(" ", "")
        if not (number.isdigit() and len(number) == 16):
            raise PaymentError("Kart numarası 16 haneli olmalıdır.")
        month, year = payment.expiry.split("/")
        now = datetime.now()
        if (2000 + int(year), int(month)) < (now.year, now.month):
            raise PaymentError("Kartın son kullanma tarihi geçmiş.")
        if number == DECLINED_TEST_CARD:
            raise PaymentError("Ödeme banka tarafından reddedildi.")
        if amount <= 0:
            raise PaymentError("Ödeme tutarı geçersiz.")
        return PaymentResult(reference=f"ODM-{random_code(10)}", card_last4=number[-4:])
