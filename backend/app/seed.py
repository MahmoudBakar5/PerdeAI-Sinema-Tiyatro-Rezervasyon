"""İlk çalıştırmada örnek verileri yükler."""
from datetime import datetime, timedelta

from sqlmodel import Session

from app.models.entities import Booking, Event
from app.repositories.event_repository import EventRepository
from app.repositories.user_repository import UserRepository
from app.schemas.dto import PaymentInfo
from app.services.auth_service import AuthService
from app.services.reservation_facade import ReservationFacade

# (başlık, kategori, tür, açıklama, salon, gün sonra, saat, süre, fiyat, puan, etiketler, renk)
SEED_EVENTS = [
    ("Yıldızların Ötesinde", "cinema", "Bilim Kurgu",
     "Son derin uzay mekiğinin mürettebatı, Dünya'dan gelen gizemli bir sinyalin izini sürüyor.",
     "Salon 1 - IMAX", 2, 20, 148, 220, 8.7, "uzay,gelecek,macera", "#4f46e5"),
    ("Kayıp Şehrin Sırrı", "cinema", "Gerilim",
     "Bir arkeolog, Kapadokya'nın altındaki unutulmuş şehirde yüzyıllık bir sırrın peşine düşer.",
     "Salon 2", 3, 21, 122, 180, 8.1, "gizem,macera,tarih", "#b91c1c"),
    ("Minik Kaptan", "cinema", "Animasyon",
     "Küçük bir martı, ailesini bulmak için İstanbul Boğazı boyunca renkli bir yolculuğa çıkar.",
     "Salon 3", 4, 14, 95, 150, 8.4, "aile,çocuk,komedi", "#0891b2"),
    ("Bir Yaz Gecesi Karmaşası", "theatre", "Komedi",
     "Aynı yazlığı kiralayan iki ailenin yanlış anlaşılmalarla dolu, kahkaha garantili hikâyesi.",
     "Büyük Sahne", 5, 20, 130, 260, 9.0, "komedi,aile,klasik", "#d97706"),
    ("Galata'da Son Mektup", "theatre", "Dram",
     "Elli yıl sonra ulaşan bir mektup, iki eski âşığı Galata'da yeniden karşı karşıya getirir.",
     "Oda Tiyatrosu", 6, 19, 105, 240, 8.8, "romantik,aşk,duygusal", "#be185d"),
    ("Anadolu Ezgileri Müzikali", "theatre", "Müzikal",
     "Anadolu'nun yedi bölgesinden türküler, dans ve canlı orkestrayla sahnede buluşuyor.",
     "Açık Sahne", 7, 16, 115, 300, 9.2, "müzik,dans,tarih", "#047857"),
]

# (etkinlik sırası, koltuklar, kaç gün önce alındı)
SEED_BOOKINGS = [
    (0, ["D5", "D6"], 4),
    (1, ["E3", "E4", "E5"], 3),
    (3, ["C4", "C5", "C6", "C7"], 2),
    (4, ["B5", "B6"], 1),
    (5, ["D4"], 0),
]

DEMO_PAYMENT = PaymentInfo(card_holder="Demo Kullanıcı", card_number="4242424242424242",
                           expiry="12/99", cvv="123")


def seed_database(session: Session) -> None:
    users = UserRepository(session)
    auth = AuthService(session)
    if users.find_by_username("admin") is None:
        auth.create_user("admin", "Sistem Yöneticisi", "a12345", role="admin")
    demo = users.find_by_username("demo") or auth.create_user("demo", "Demo Kullanıcı", "123456")

    events = EventRepository(session)
    if events.list_all():
        refresh_demo_dates(session)
        return

    now = datetime.now()
    created = []
    for (title, category, genre, description, venue, days, hour, duration,
         price, rating, tags, color) in SEED_EVENTS:
        starts_at = (now + timedelta(days=days)).replace(hour=hour, minute=0, second=0, microsecond=0)
        created.append(events.add(Event(
            title=title, category=category, genre=genre, description=description, venue=venue,
            starts_at=starts_at, duration_min=duration, base_price=price, rating=rating,
            tags=tags, poster_color=color, is_demo=True,
        )))
    session.commit()

    facade = ReservationFacade(session)
    for event_index, seats, days_ago in SEED_BOOKINGS:
        response = facade.reserve(demo, created[event_index].id, seats, DEMO_PAYMENT)
        booking = session.get(Booking, response.id)
        booking.created_at = now - timedelta(days=days_ago)
        session.add(booking)
    session.commit()


def refresh_demo_dates(session: Session) -> None:
    """Tarihi geçmiş örnek seansları tam haftalar halinde ileri taşır.

    Böylece proje aylar sonra açıldığında da sunum yapılabilir; yöneticinin
    eklediği veya düzenlediği etkinliklere dokunulmaz.
    """
    now = datetime.now()
    for event in EventRepository(session).list_all():
        if event.is_demo and event.starts_at <= now:
            weeks = (now - event.starts_at).days // 7 + 1
            event.starts_at += timedelta(weeks=weeks)
            session.add(event)
    session.commit()
