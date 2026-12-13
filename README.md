# PerdeAI — Akıllı Sinema ve Tiyatro Rezervasyon Sistemi

**PerdeAI**, *Yazılım Tasarımı ve Mimarisi* dersi kapsamında **Katmanlı Mimari (Layered Architecture)**, **Repository Deseni** ve **5 temel Tasarım Deseni (Singleton, Factory Method, Strategy, Observer, Facade)** kullanılarak geliştirilmiş tam kapsamlı bir sinema ve tiyatro rezervasyon platformudur.

---

## Öne Çıkan Özellikler

* **Rol Bazlı Kimlik Doğrulama:** Tam ekran sinematik giriş ekranı. Yönetici (`admin` / `a12345`) girişi ile **Yönetim Paneli** ve **Müşteri Ekranı** arasında anlık geçiş; müşteriler için yeni kayıt ve demo girişi (`demo` / `123456`). PBKDF2-HMAC-SHA256 şifre özetleme ve token tabanlı API güvenliği.
* **Canlı Etkileşimli Koltuk Haritası (Observer + WebSockets):** 6 sıra (A–F) x 10 koltuk düzeninde Standart, VIP (`+60₺`) ve Balkon (`+20₺`) kategorileri. Bir koltuk rezerve edildiğinde veya iptal edildiğinde tüm açık tarayıcılarda sayfa yenilenmeden anlık güncellenir.
* **Çift Rezervasyon (Race Condition) Koruması:** Veritabanı seviyesinde `UNIQUE(event_id, seat_code)` kısıtlaması ve güvenli işlem sırası sayesinde aynı koltuğa gelen 30 eşzamanlı istekten yalnızca biri başarılı olur; ödeme yalnızca koltuk kilitlendikten sonra alınır.
* **Akıllı Koltuk Seçici (Strategy Pattern):** Kullanıcı kişi sayısını (1–6) ve stratejisini (**En İyi Görüş Açısı** veya **En Ekonomik**) seçtiğinde sistem uygun ardışık koltukları hesaplayarak Türkçe gerekçesiyle önerir.
* **Çevrimdışı Kural Tabanlı Öneri Asistanı:** Harici LLM veya API anahtarına ihtiyaç duymadan Türkçe anahtar kelimeleri ve kullanıcının geçmiş rezervasyonlarını puanlayarak kişiselleştirilmiş gösterim önerileri sunar.
* **Ödeme Simülasyonu, QR Bilet ve "Biletlerim":** Başarılı/reddedilen test kartlarıyla gerçekçi ödeme akışı, `TicketFactory` ile oluşturulan Base64 PNG **QR kodlu dijital biletler** ve canlı koltuk iadesi yapan bilet iptal özelliği.
* **Analitik Yönetim Paneli (`Yönetim Paneli`):** Canlı KPI kartları, **Recharts** gelir/doluluk grafikleri, etkinlik CRUD (Ekle/Düzenle/Sil), gişe QR/bilet doğrulama (`Check-in`) ve rezervasyon yönetimi.
* **Güncel Örnek Veriler ve Otomatik Testler:** İlk açılışta veritabanı otomatik oluşturulur; geçmiş tarihli örnek gösterimler tam haftalar halinde ileri kaydırılır. `pytest` ile 19 otomatik birim/entegrasyon testi içerir.

---

## Kullanılan Mimari ve Tasarım Desenleri

| Bileşen / Desen | Kategori | Projedeki Rolü |
| :--- | :--- | :--- |
| **Katmanlı Mimari + Repository** | Mimari | Sunum (`frontend`), API (`routers`), İş Mantığı (`services`/`patterns`) ve Veri Erişim (`repositories`) katmanlarını ayırır. |
| **Singleton** | Yaratımsal | `DatabaseManager` ile SQLite motoru ve oturum yönetiminin tek örnek üzerinden yürütülmesini sağlar. |
| **Factory Method** | Yaratımsal | `TicketFactory` aracılığıyla `CinemaTicket` ve `TheatreTicket` nesnelerini ve QR kodlarını üretir. |
| **Strategy** | Davranışsal | Dinamik koltuk fiyatlandırması (`Standard`, `VIP`, `Balcony`) ve akıllı koltuk seçim stratejilerini (`OptimalCenter`, `Economic`) birbirinden bağımsız kılar. |
| **Observer** | Davranışsal | `SeatSubject` ve `WebSocketObserver` ile koltuk durumu değişikliklerini tüm istemcilere anlık yayınlar. |
| **Facade** | Yapısal | `ReservationFacade` ile koltuk kilitleme, fiyatlama, ödeme, kayıt, bilet üretimi ve WebSocket bildirimini tek arayüzde toplar. |

---

## Teknoloji Yığını

| Katman | Teknolojiler |
| :--- | :--- |
| **Backend** | Python 3.11+, FastAPI, Uvicorn, WebSockets, SQLModel (SQLite), `qrcode[pil]`, `pytest` |
| **Frontend** | React 18, Vite, TypeScript, Tailwind CSS, Framer Motion, Recharts, Lucide React |
| **Dokümantasyon** | Markdown, Mermaid (UML Class & Use Case Diyagramları) |

---

## Klasör Yapısı

```text
PerdeAI/
├── backend/
│   ├── core/            # DatabaseManager (Singleton), güvenlik ve PBKDF2 token yönetimi
│   ├── models/          # SQLModel varlıkları (User, Event, Booking + UNIQUE kısıtlaması)
│   ├── schemas/         # Pydantic istek/yanıt DTO şemaları
│   ├── repositories/    # Soyut BaseRepository ve somut depo sınıfları (DIP/ISP)
│   ├── patterns/        # Strategy, Factory Method, Observer ve Facade uygulamaları
│   ├── services/        # Auth, Event ve kural tabanlı AI öneri servisleri
│   ├── routers/         # FastAPI REST & WebSocket yönlendiricileri
│   ├── tests/           # 19 adet pytest birim ve eşzamanlılık testi
│   ├── main.py          # FastAPI giriş noktası ve başlangıç veri tohumlama (seeding)
│   ├── run.py           # Uvicorn sunucu başlatıcı
│   └── requirements.txt # Python bağımlılıkları
├── frontend/            # React + Vite + TypeScript + Tailwind + Framer Motion + Recharts
├── setup_and_run.bat    # Windows tek tıkla kurulum ve başlatma betiği
├── .gitignore           # GitHub temizliği için hariç tutma kuralları
├── PROJE_RAPORU.md      # Değerlendirme kriterlerine birebir uyumlu proje raporu (UML + SOLID)
├── SUNUM_REHBERI.md     # Savunma ve jüri soru-cevap rehberi
└── README.md            # Proje tanıtım ve kurulum dokümanı
```

---

## Kurulum ve Çalıştırma (Windows)

### Gereksinimler
* **Python 3.11+** (`PATH` değişkenine ekli)
* **Node.js 18+ (LTS)**

### Yöntem 1: Tek Tıkla Başlatma (Önerilen)
1. Proje klasöründeki **`setup_and_run.bat`** dosyasına çift tıklayın.
2. Betik otomatik olarak `backend\.venv` sanal ortamını oluşturur, Python ve Node.js paketlerini yükler, hem FastAPI (`8000`) hem Vite React (`5173`) sunucularını başlatır ve tarayıcıyı açar.

### Yöntem 2: Manuel Terminal Kurulumu

**1. Backend Başlatma:**
```bat
cd /d E:\MW\backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python run.py
```
Backend API ve Swagger dokümantasyonu: `http://127.0.0.1:8000/docs`

**2. Frontend Başlatma (İkinci bir terminalde):**
```bat
cd /d E:\MW\frontend
npm install
npm run dev
```
Uygulama arayüzü: `http://localhost:5173`

**3. Otomatik Testleri Çalıştırma:**
```bat
cd /d E:\MW\backend
.venv\Scripts\activate
python -m pytest -v
```

---

## Demo Giriş ve Test Kartı Bilgileri

| Hesap Türü | Kullanıcı Adı | Şifre | Yetki |
| :--- | :--- | :--- | :--- |
| **Yönetici (Admin)** | `admin` | `a12345` | Yönetim Paneli + Müşteri Ekranı geçişi |
| **Demo Müşteri** | `demo` | `123456` | Gösterim arama, koltuk seçimi, Biletlerim, İptal |

* **Ödeme Simülasyonu — Onaylanan Kart:** `4242 4242 4242 4242` (gelecek bir son kullanma tarihi ile)
* **Ödeme Simülasyonu — Reddedilen Kart:** `4000 0000 0000 0002`

---

## Akademik Belgeler
* Detaylı mimari gerekçelendirme, tasarım desenleri, **UML Class & Use Case Diyagramları** ve **SOLID/DRY/KISS/YAGNI** tablosu için: [`PROJE_RAPORU.md`](./PROJE_RAPORU.md)
* Jüri sunumu ve teknik soru-cevap hazırlığı için: [`SUNUM_REHBERI.md`](./SUNUM_REHBERI.md)

**Geliştirici:** Mahmoud Bakar
