"""Yapay zekâ destekli etkinlik önerisi.

Harici bir servise ihtiyaç duymayan, açıklanabilir içerik tabanlı bir puanlama
modelidir: Türkçe serbest metinden niyet çıkarır, kullanıcının bilet geçmişiyle
birleştirir ve her öneri için gerekçe üretir.
"""
import re
from dataclasses import dataclass

from sqlmodel import Session

from app.models.entities import User
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.schemas.dto import EventResponse, RecommendationResponse
from app.services.event_service import EventService

_FOLD = str.maketrans("çğıöşüâîû", "cgiosuaiu")
_NEGATIONS = {"istemiyorum", "olmasin", "sevmem", "sevmiyorum", "haric", "degil"}

# Niyet -> (kullanıcının yazabileceği kökler, etkinlik etiket/tür kökleri, gerekçe)
_INTENTS: dict[str, tuple[tuple[str, ...], tuple[str, ...], str]] = {
    "comedy": (("komedi", "gul", "eglen", "kahkaha", "nese"), ("komedi",), "Gülmek istediğiniz için"),
    "drama": (("dram", "duygusal", "aglat", "huzun"), ("dram",), "Duygusal bir hikâye aradığınız için"),
    "scifi": (("bilimkurgu", "bilim", "uzay", "gelecek", "robot"), ("bilim kurgu", "uzay"), "Bilim kurgu ilginize uygun"),
    "thriller": (("gerilim", "gizem", "korku", "polisiye", "heyecan", "dedektif"), ("gerilim", "gizem"), "Heyecan ve gizem arayışınıza uygun"),
    "family": (("aile", "cocuk", "animasyon", "yegen"), ("aile", "animasyon"), "Ailece izlemeye uygun"),
    "romance": (("romantik", "ask", "sevgili", "randevu"), ("romantik", "ask"), "Romantik bir akşam için"),
    "music": (("muzik", "muzikal", "sarki", "dans"), ("müzikal", "müzik"), "Müzik dolu bir deneyim"),
    "history": (("tarih", "klasik", "donem"), ("tarih", "klasik"), "Tarihî anlatı ilginize uygun"),
}
_CATEGORY_WORDS = {"cinema": ("sinema", "film"), "theatre": ("tiyatro", "oyun", "sahne")}
_CHEAP_WORDS = ("ucuz", "ekonomik", "uygun", "hesapli", "ogrenci")


def fold(text: str) -> str:
    """Türkçe karakterleri sadeleştirerek küçük harfe çevirir."""
    return text.replace("İ", "i").replace("I", "ı").lower().translate(_FOLD)


def _matches(token: str, stem: str) -> bool:
    # Kısa kökler yanlış eşleşmesin ("aşk" ile "asker" gibi).
    if len(stem) <= 3:
        return token in {stem, stem + "i", stem + "li", stem + "lik"}
    return token.startswith(stem)


@dataclass(frozen=True)
class Intent:
    wanted: frozenset[str]
    unwanted: frozenset[str]
    category: str | None
    cheap: bool
    weekend: bool
    evening: bool


def _intent_keys(token: str) -> list[str]:
    return [key for key, (stems, _, _) in _INTENTS.items() if any(_matches(token, s) for s in stems)]


def _is_negated(tokens: list[str], index: int) -> bool:
    """"korku filmi istemiyorum" gibi ifadelerde olumsuzluğu yakalar.

    Araya başka bir niyet kelimesi girerse olumsuzluk ona aittir:
    "komedi olsun, gerilim olmasın" komediyi olumsuzlamaz.
    """
    for word in tokens[index + 1 : index + 3]:
        if word in _NEGATIONS:
            return True
        if _intent_keys(word):
            return False
    return False


def parse_intent(query: str) -> Intent:
    tokens = re.findall(r"[a-z0-9]+", fold(query))
    wanted: set[str] = set()
    unwanted: set[str] = set()
    category = None
    for index, token in enumerate(tokens):
        negated = _is_negated(tokens, index)
        for key in _intent_keys(token):
            (unwanted if negated else wanted).add(key)
        for name, words in _CATEGORY_WORDS.items():
            if not negated and any(token.startswith(word) for word in words):
                category = name
    joined = " ".join(tokens)
    return Intent(
        wanted=frozenset(wanted - unwanted),
        unwanted=frozenset(unwanted),
        category=category,
        cheap=any(token.startswith(word) for token in tokens for word in _CHEAP_WORDS),
        weekend="hafta son" in joined,
        evening=any(token.startswith(("aksam", "gece")) for token in tokens),
    )


def _event_has(event: EventResponse, key: str) -> bool:
    haystack = fold(" ".join([event.genre, *event.tags]))
    return any(fold(stem) in haystack for stem in _INTENTS[key][1])


class RecommendationService:
    def __init__(self, session: Session) -> None:
        self.event_service = EventService(session)
        self.events = EventRepository(session)
        self.bookings = BookingRepository(session)

    def recommend(self, user: User, query: str, limit: int = 3) -> list[RecommendationResponse]:
        intent = parse_intent(query)
        history = [b for b in self.bookings.list_for_user(user.id) if b.status == "confirmed"]
        booked_ids = {b.event_id for b in history}
        liked_genres = {self.events.get(event_id).genre for event_id in booked_ids}

        candidates = [e for e in self.event_service.list_upcoming() if e.available_seats > 0]
        if not candidates:
            return []
        lowest = min(e.price_from for e in candidates)
        highest = max(e.price_from for e in candidates)

        results = []
        for event in candidates:
            score = event.rating * 0.4
            reasons: list[str] = []

            for key in sorted(intent.wanted):
                if _event_has(event, key):
                    score += 5
                    reasons.append(_INTENTS[key][2])
            score -= 10 * sum(_event_has(event, key) for key in intent.unwanted)

            if intent.category:
                if event.category == intent.category:
                    score += 4
                    reasons.append("Tercih ettiğiniz etkinlik türünde")
                else:
                    score -= 5
            if intent.cheap:
                affordability = 1 - (event.price_from - lowest) / max(highest - lowest, 1)
                score += 4 * affordability
                if affordability >= 0.6:
                    reasons.append(f"Bütçe dostu: {event.price_from} TL'den başlıyor")
            if intent.weekend and event.starts_at.weekday() >= 5:
                score += 3
                reasons.append("Hafta sonu seansı")
            if intent.evening and event.starts_at.hour >= 19:
                score += 2
                reasons.append("Akşam seansı")

            if event.id in booked_ids:
                score -= 3
            elif event.genre in liked_genres:
                score += 2
                reasons.append(f"Daha önce {event.genre} türünde bilet aldınız")
            if event.rating >= 8.5:
                reasons.append(f"İzleyici puanı yüksek ({event.rating:.1f}/10)")
            if not reasons:
                reasons.append("Yaklaşan popüler etkinliklerden")

            results.append(RecommendationResponse(event=event, score=round(score, 2), reasons=reasons))

        results.sort(key=lambda r: (-r.score, r.event.starts_at))
        return results[:limit]
