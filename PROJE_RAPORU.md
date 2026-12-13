# Yazılım Tasarımı ve Mimarisi — Proje Raporu

**Proje Adı:** PerdeAI — Akıllı Sinema ve Tiyatro Rezervasyon Sistemi  
**Ders:** Yazılım Tasarımı ve Mimarisi  
**Geliştirici:** Mahmoud Bakar  
**Teknoloji Yığını:** Python (FastAPI, SQLModel, WebSockets), React 18 (Vite, TypeScript, Tailwind CSS, Framer Motion, Recharts), SQLite

---

## 1. Problem Tanımı ve Gereksinim Analizi (%5)

### 1.1 Problem Tanımı ve Amaç
Geleneksel sinema ve tiyatro rezervasyon sistemlerinde üç temel mühendislik problemi öne çıkmaktadır:
1. **Eşzamanlılık ve Çift Rezervasyon (Race Condition):** Yoğun saatlerde iki kullanıcının aynı koltuğu eşzamanlı seçmesi, veritabanı tutarsızlıklarına ve müşteri memnuniyetsizliğine yol açmaktadır.
2. **Karar Verme ve Koltuk Seçim Zorluğu:** Kullanıcılar hem ilgi alanlarına uygun etkinliği hem de salonun en iyi görüş/akustik açısına veya bütçelerine uygun yan yana boş koltukları manuel aramak zorunda kalmaktadır.
3. **Sıkı Bağımlılık ve Bakım Maliyeti:** Fiyatlandırma, ödeme, bilet oluşturma ve bildirim mantığının tek bir katmanda toplandığı monolitik yapılar, yeni bir bilet türü veya fiyat politikası eklendiğinde mevcut kodun bozulmasına neden olmaktadır.

**PerdeAI**, bu problemleri temiz bir **Katmanlı Mimari** ve probleme özgü **5 Tasarım Deseni** ile çözerek hem yüksek tutarlılıklı anlık rezervasyon hem de genişletilebilir bir yazılım altyapısı sunmayı amaçlar.

### 1.2 Fonksiyonel Gereksinimler
* **FR-01 (Rol Bazlı Kimlik Doğrulama):** Sistem açılışında kullanıcıyı giriş ekranıyla karşılamalı; Yönetici (`admin` / `a12345`) ve Müşteri (`demo` / `123456` veya yeni kayıt) rollerini token bazlı yetkilendirme ile ayırmalıdır.
* **FR-02 (Gösterim Kataloğu ve Filtreleme):** Kullanıcılar sinema ve tiyatro gösterimlerini kategori, tür ve anahtar kelimeye göre arayabilmeli, kalan boş koltuk sayılarını anlık görebilmelidir.
* **FR-03 (Canlı Koltuk Haritası):** 6 sıra (A–F) x 10 koltuk düzeni Standart, VIP (`+60₺`) ve Balkon (`+20₺`) fiyatlandırmalarıyla sunulmalı ve WebSocket üzerinden tüm istemcilerde canlı senkronize olmalıdır.
* **FR-04 (Strateji Tabanlı Akıllı Koltuk Seçimi):** Kullanıcı kişi sayısını (1–6) ve tercih ettiği stratejiyi (*En İyi Görüş Açısı* veya *En Ekonomik*) seçtiğinde sistem uygun yan yana koltukları otomatik önermelidir.
* **FR-05 (Kural Tabanlı Etkinlik Önerisi):** Harici API gerektirmeyen çevrimdışı puanlama motoru, Türkçe kullanıcı isteklerini ve geçmiş rezervasyon alışkanlıklarını değerlendirerek gerekçeli öneriler üretmelidir.
* **FR-06 (Güvenli Ödeme Simülasyonu, QR Bilet ve İptal):** Ödeme yalnızca koltuklar veritabanında güvenceye alındıktan sonra alınmalı; başarılı işlemde benzersiz kodlu Base64 PNG QR bilet üretilmeli; müşteri "Biletlerim" ekranından biletini görüntüleyebilmeli veya iptal ederek koltukları anlık serbest bırakabilmelidir.
* **FR-07 (Yönetim Paneli ve Gişe Check-in):** Yönetici; gelir/doluluk grafiklerini izleyebilmeli, gösterim ekleyip düzenleyip silebilmeli ve gişede bilet kodunu doğrulayarak mükerrer girişleri engelleyebilmelidir.

### 1.3 Fonksiyonel Olmayan Gereksinimler
* **NFR-01 (Veri Tutarlılığı ve Eşzamanlılık):** Aynı koltuk için gelen 30 eşzamanlı istekten yalnızca biri başarılı olmalı, diğerleri `HTTP 409 Conflict` ile reddedilmelidir.
* **NFR-02 (Güvenlik):** Şifreler düz metin olarak değil PBKDF2-HMAC-SHA256 + rastgele tuz (salt) ile saklanmalı, yönetici uç noktaları yetkisiz erişime kapatılmalıdır.
* **NFR-03 (Genişletilebilirlik ve Bakım Kolaylığı):** Yeni bir fiyatlandırma kuralı, koltuk seçim stratejisi veya bilet tipi eklenmesi mevcut iş mantığında değişiklik gerektirmemelidir.
* **NFR-04 (Test Edilebilirlik ve Taşınabilirlik):** Çekirdek iş mantığı `pytest` ile otomatik test edilebilmeli ve sistem tek betikle (`setup_and_run.bat`) kurulup çalıştırılabilmelidir.

---

## 2. Yazılım Mimarisi Seçimi ve Tasarım Desenlerinin Kullanımı (%45)

### 2.1 Seçilen Mimari: Katmanlı Mimari (Layered Architecture) + Repository Deseni

PerdeAI arka ucu (backend) dört net sorumluluk katmanına ayrılmıştır:
1. **Sunum / İstemci Katmanı (`frontend/`):** React 18 + Vite + TypeScript tabanlı tek sayfa uygulaması (SPA). İş kuralı barındırmaz; REST ve WebSocket aracılığıyla sunucuyla haberleşir.
2. **API / Yönlendirme Katmanı (`backend/routers/` & `schemas/`):** HTTP isteklerini karşılar, Pydantic DTO şemalarıyla veri doğrulaması yapar ve istekleri ilgili servis veya Facade sınıfına iletir.
3. **İş Mantığı ve Tasarım Desenleri Katmanı (`backend/services/` & `backend/patterns/`):** Fiyatlandırma, akıllı koltuk seçimi, öneri puanlama, bilet üretimi, ödeme doğrulaması ve canlı bildirim akışını yönetir.
4. **Veri Erişim ve Kalıcılık Katmanı (`backend/repositories/` & `backend/models/` & `backend/core/`):** SQLite veritabanı bağlantısını ve CRUD sorgularını soyut `BaseRepository` arayüzü arkasında kapsüller.

**Neden Katmanlı Mimari Seçildi? (Alternatiflerle Karşılaştırma)**
* *Mikroservis Mimarisi yerine Katmanlı Mimari:* Proje kapsamı tek bir akademik/orta ölçekli rezervasyon domain'ini kapsadığından mikroservislerin getireceği dağıtık işlem (distributed transaction), ağ gecikmesi ve operasyonel karmaşıklık **YAGNI** ve **KISS** ilkelerine aykırı olurdu.
* *Spagetti / Tek Dosyalı Monolit yerine Katmanlı + Repository:* İş kurallarını HTTP yönlendiricilerinden ve SQL sorgularından ayırmak, hem 19 adet otomatik testin izole biçimde çalışmasını hem de ileride SQLite yerine PostgreSQL'e geçilmesini kolaylaştırır.

### 2.2 Kullanılan Tasarım Desenleri ve Gerekçelendirmesi

#### 1. Singleton Pattern (Yaratımsal) — `backend/core/database.py` (`DatabaseManager`)
* **Çözülen Problem:** Uygulamanın farklı servis ve repository sınıflarında her istekte yeni veritabanı motoru (`Engine`) ve bağlantı havuzu oluşturulması kaynak sızıntısına ve SQLite kilitlenme hatalarına yol açar.
* **Seçim Gerekçesi:** `DatabaseManager` sınıfı, uygulama ömrü boyunca yalnızca tek bir `Engine` örneğinin oluşturulmasını ve tüm katmanların aynı merkezi bağlantı yöneticisi üzerinden oturum (`Session`) açmasını garanti eder.

#### 2. Strategy Pattern (Davranışsal) — `backend/patterns/pricing_strategy.py` & `seat_strategy.py`
* **Çözülen Problem:** Koltuk fiyatlandırmasında (`Standart`, `VIP`, `Balkon`) ve akıllı koltuk seçiminde (*En İyi Görüş Açısı* vs. *En Ekonomik*) uzun `if/elif` blokları kullanmak kodu kırılgan hale getirir ve yeni bir kampanya/strateji (ör. *Öğrenci İndirimi* veya *Engelli Erişim Önceliği*) eklendiğinde mevcut sınıfı değiştirmeyi zorunlu kılar.
* **Seçim Gerekçesi:**
  * `PricingStrategy` soyut arayüzünden türeyen `StandardPricing`, `VIPPricing` ve `BalconyPricing` sınıfları fiyat hesabını kapsüller.
  * `SeatSelectionStrategy` soyut arayüzünden türeyen `OptimalCenterStrategy` ve `EconomicSeatStrategy` sınıfları koltuk bulma algoritmalarını çalışma zamanında (runtime) değiştirilebilir kılar.
* **Mimari Kazanç:** **Open/Closed Principle (OCP)** doğrudan sağlanır.

#### 3. Factory Method Pattern (Yaratımsal) — `backend/patterns/ticket_factory.py` (`TicketFactory`)
* **Çözülen Problem:** Sinema biletleri (salon, IMAX/Dolby bilgisi, sinema formatı) ile Tiyatro biletlerinin (sahne bilgisi, perde kuralları, kültürel etkinlik kodu) oluşturulması ve QR kod içeriğinin biçimlendirilmesi farklı ayrıntılar gerektirir. İstemci kodunun doğrudan `CinemaTicket()` veya `TheatreTicket()` sınıflarına bağımlı olması sıkı bağlılık (tight coupling) yaratır.
* **Seçim Gerekçesi:** `TicketFactory` (veya kategoriye göre seçilen alt fabrikalar), etkinlik kategorisine uygun dijital bilet nesnesini ve Base64 PNG QR görüntüsünü tek bir üretim noktası üzerinden oluşturur. Ayrıca yönetici rezervasyon listesinde gereksiz performans kaybını önlemek için QR üretimi yalnızca bilet oluşturma/görüntüleme anında tetiklenir.

#### 4. Observer Pattern (Davranışsal) — `backend/patterns/seat_observer.py` (`SeatSubject`, `WebSocketObserver`)
* **Çözülen Problem:** Bir kullanıcı koltuk rezerve ettiğinde veya iptal ettiğinde aynı gösterimi inceleyen diğer tüm tarayıcıların anında bilgilendirilmesi gerekir; ancak rezervasyon servisinin doğrudan WebSocket soket listesini yönetmesi tek sorumluluk ilkesini bozar.
* **Seçim Gerekçesi:** `SeatSubject` (yayınlayıcı) etkinlik bazında abone olan `WebSocketObserver` nesnelerini tutar. Rezervasyon veya iptal tamamlandığında `notify()` çağrılır ve tüm ilgili istemcilere güncel dolu koltuk listesi yayınlanır. İleride e-posta veya SMS bildirim gözlemcisi (`EmailObserver`) eklemek mevcut kodu değiştirmeden mümkündür.

#### 5. Facade Pattern (Yapısal) — `backend/patterns/booking_facade.py` (`ReservationFacade`)
* **Çözülen Problem:** Bir bilet rezervasyonu arka planda 6 farklı alt sistemin koordineli çalışmasını gerektirir: (1) Etkinlik ve koltuk doğrulama, (2) `PricingStrategy` ile dinamik fiyat hesabı, (3) Koltukların veritabanında `UNIQUE` kısıtlamasıyla güvenceye alınması, (4) Ödeme simülasyonunun yalnızca koltuk güvenceye alındıktan sonra çalıştırılması (reddedilirse rollback), (5) `TicketFactory` ile QR bilet üretimi, (6) `SeatSubject` üzerinden canlı WebSocket yayını.
* **Seçim Gerekçesi:** `ReservationFacade`, bu karmaşık orkestrasyonu router katmanından gizleyerek tek ve temiz bir `create_reservation()` / `cancel_reservation()` arayüzü sunar. Bu sayede **Low Coupling** ve yüksek okunabilirlik elde edilir.

---

## 3. UML Class Diagram (%10)

Aşağıdaki UML Sınıf Diyagramı; sistemdeki ana varlık sınıflarını, soyut arayüzleri (`<<interface>>`), 5 tasarım desenini, sınıf niteliklerini, metotlarını, ilişkileri ve çoklukları (`1`, `0..*`, `1..*`) göstermektedir:

```mermaid
classDiagram
    %% ===== CORE & ENTITIES =====
    class DatabaseManager {
        -DatabaseManager _instance
        -Engine _engine
        +get_instance() DatabaseManager
        +get_session() Session
        +init_db() void
    }

    class User {
        +int id
        +str username
        +str full_name
        +str password_hash
        +str role
        +datetime created_at
    }

    class Event {
        +int id
        +str title
        +str category
        +str genre
        +str duration
        +float rating
        +str hall_name
        +datetime show_time
        +int base_price
    }

    class Booking {
        +int id
        +int event_id
        +int user_id
        +str seat_code
        +str seat_type
        +str customer_name
        +int price
        +str ticket_code
        +bool checked_in
        +datetime created_at
    }

    %% ===== REPOSITORIES =====
    class BaseRepository~T~ {
        <<interface>>
        +get_by_id(id: int) T
        +get_all() List~T~
        +add(entity: T) T
        +delete(entity: T) void
    }

    class UserRepository {
        +get_by_username(username: str) User
    }

    class EventRepository {
        +filter_events(category: str, search: str, genre: str) List~Event~
    }

    class BookingRepository {
        +get_booked_seats(event_id: int) List~str~
        +get_by_ticket_code(code: str) List~Booking~
        +get_by_user_id(user_id: int) List~Booking~
    }

    %% ===== STRATEGY PATTERN (PRICING & SEATS) =====
    class PricingStrategy {
        <<interface>>
        +calculate_price(base_price: int) int
        +get_seat_type() str
    }

    class StandardPricing {
        +calculate_price(base_price: int) int
        +get_seat_type() str
    }

    class VIPPricing {
        +int surcharge
        +calculate_price(base_price: int) int
        +get_seat_type() str
    }

    class BalconyPricing {
        +int surcharge
        +calculate_price(base_price: int) int
        +get_seat_type() str
    }

    class SeatSelectionStrategy {
        <<interface>>
        +select_seats(booked: Set~str~, count: int) Tuple~List~str~, str~
    }

    class OptimalCenterStrategy {
        +select_seats(booked: Set~str~, count: int) Tuple~List~str~, str~
    }

    class EconomicSeatStrategy {
        +select_seats(booked: Set~str~, count: int) Tuple~List~str~, str~
    }

    %% ===== FACTORY METHOD PATTERN =====
    class DigitalTicket {
        <<abstract>>
        +str ticket_code
        +str event_title
        +List~str~ seats
        +int total_price
        +generate_qr() str
        +get_ticket_label() str
    }

    class CinemaTicket {
        +get_ticket_label() str
    }

    class TheatreTicket {
        +get_ticket_label() str
    }

    class TicketFactory {
        +create_ticket(event: Event, bookings: List~Booking~) DigitalTicket
    }

    %% ===== OBSERVER PATTERN =====
    class SeatObserver {
        <<interface>>
        +update(event_id: int, booked_seats: List~str~) void
    }

    class WebSocketObserver {
        -WebSocket websocket
        +update(event_id: int, booked_seats: List~str~) void
    }

    class SeatSubject {
        -Dict~int, List~SeatObserver~~ _observers
        +attach(event_id: int, observer: SeatObserver) void
        +detach(event_id: int, observer: SeatObserver) void
        +notify(event_id: int, booked_seats: List~str~) void
    }

    %% ===== FACADE & AI SERVICE =====
    class ReservationFacade {
        -EventRepository event_repo
        -BookingRepository booking_repo
        -SeatSubject seat_subject
        -TicketFactory ticket_factory
        +create_reservation(user: User, req: BookingRequest) TicketResponse
        +cancel_reservation(user: User, ticket_code: str) void
        +pick_smart_seats(event_id: int, count: int, mode: str) SmartSeatResponse
    }

    class AIRecommenderService {
        +recommend(prompt: str, events: List~Event~, history: List~Booking~) RecommendationResponse
    }

    %% ===== RELATIONSHIPS & MULTIPLICITIES =====
    User "1" --> "0..*" Booking : yapar
    Event "1" *-- "0..*" Booking : icerir

    BaseRepository <|.. UserRepository
    BaseRepository <|.. EventRepository
    BaseRepository <|.. BookingRepository

    UserRepository ..> DatabaseManager : uses
    EventRepository ..> DatabaseManager : uses
    BookingRepository ..> DatabaseManager : uses

    PricingStrategy <|.. StandardPricing
    PricingStrategy <|.. VIPPricing
    PricingStrategy <|.. BalconyPricing

    SeatSelectionStrategy <|.. OptimalCenterStrategy
    SeatSelectionStrategy <|.. EconomicSeatStrategy

    DigitalTicket <|-- CinemaTicket
    DigitalTicket <|-- TheatreTicket
    TicketFactory ..> DigitalTicket : creates

    SeatObserver <|.. WebSocketObserver
    SeatSubject "1" o-- "0..*" SeatObserver : notifies

    ReservationFacade "1" --> "1" EventRepository : uses
    ReservationFacade "1" --> "1" BookingRepository : uses
    ReservationFacade "1" --> "1" SeatSubject : triggers
    ReservationFacade "1" --> "1" TicketFactory : delegates
    ReservationFacade ..> PricingStrategy : applies
    ReservationFacade ..> SeatSelectionStrategy : applies
    AIRecommenderService ..> Event : scores
    AIRecommenderService ..> Booking : analyzes
```

---

## 4. UML Use Case Diagram (%5)

Aşağıdaki UML Kullanım Senaryosu Diyagramı, sistem sınırlarını, `Müşteri` ve `Yönetici` aktörlerini, temel kullanım senaryolarını ve `<<include>>` / `<<extend>>` ilişkilerini göstermektedir:

```mermaid
flowchart LR
    Customer((Müşteri))
    Admin((Yönetici))

    subgraph PerdeAI["PerdeAI — Akıllı Sinema ve Tiyatro Rezervasyon Sistemi"]
        UC_Login([Giriş Yap])
        UC_Reg([Müşteri Kaydı Oluştur])
        UC_Browse([Gösterimleri Ara ve Filtrele])
        UC_AI([Kural Tabanlı AI Öneri Al])
        UC_Seat([Canlı Haritadan Koltuk Seç])
        UC_SmartSeat([Akıllı Koltuk Stratejisi Kullan])
        UC_Book([Rezervasyon Yap])
        UC_Pay([Ödeme Simülasyonu Gerçekleştir])
        UC_QR([QR Kodlu Dijital Bilet Üret])
        UC_MyTickets([Biletlerimi Görüntüle])
        UC_Cancel([Rezervasyon İptal Et])
        UC_KPI([Gelir ve Doluluk Grafiklerini İzle])
        UC_CRUD([Gösterim Ekle / Düzenle / Sil])
        UC_CheckIn([Gişe Bilet Doğrulama Check-in])
    end

    Customer --> UC_Login
    Customer --> UC_Reg
    Customer --> UC_Browse
    Customer --> UC_AI
    Customer --> UC_Seat
    Customer --> UC_Book
    Customer --> UC_MyTickets

    Admin --> UC_Login
    Admin --> UC_KPI
    Admin --> UC_CRUD
    Admin --> UC_CheckIn
    Admin -. "Müşteri Ekranı Geçişi" .-> UC_Browse

    UC_SmartSeat -. "<<extend>>" .-> UC_Seat
    UC_Cancel -. "<<extend>>" .-> UC_MyTickets
    UC_Book -. "<<include>>" .-> UC_Pay
    UC_Book -. "<<include>>" .-> UC_QR
    UC_Book -. "<<include>>" .-> UC_Seat
```

---

## 5. Yazılım Tasarım İlkelerine Uygunluk (%15)

| İlke | Sistemdeki Somut Uygulama ve Kanıt |
| :--- | :--- |
| **S — Single Responsibility (SRP)** | Her sınıf tek bir değişim nedenine sahiptir: `security.py` yalnızca şifre/token güvenliğini, `pricing_strategy.py` yalnızca fiyat hesabını, `ticket_factory.py` yalnızca bilet/QR üretimini, `seat_observer.py` yalnızca WebSocket bildirimlerini yönetir. |
| **O — Open/Closed (OCP)** | `PricingStrategy` ve `SeatSelectionStrategy` arayüzleri sayesinde mevcut rezervasyon koduna dokunmadan yeni bir fiyat kuralı (ör. *Öğrenci İndirimi*) veya koltuk seçme algoritması eklenebilir. |
| **L — Liskov Substitution (LSP)** | `StandardPricing`, `VIPPricing` ve `BalconyPricing` sınıflarının tamamı `PricingStrategy` beklenen her yerde davranış bozulmadan birbirinin yerine kullanılabilir. Aynı şekilde `CinemaTicket` ve `TheatreTicket`, `DigitalTicket` sözleşmesini eksiksiz sağlar. |
| **I — Interface Segregation (ISP)** | Tek bir devasa servis arayüzü yerine küçük, odaklanmış arayüzler tanımlanmıştır: `PricingStrategy`, `SeatSelectionStrategy`, `SeatObserver` ve repository bazlı arayüzler. Hiçbir sınıf kullanmadığı bir metodu uygulamak zorunda kalmaz. |
| **D — Dependency Inversion (DIP)** | Üst seviye `ReservationFacade`, somut SQL sorgularına veya somut WebSocket listelerine değil; `BaseRepository`, `PricingStrategy`, `SeatSelectionStrategy` ve `SeatObserver` soyutlamalarına bağımlıdır. |
| **DRY (Don't Repeat Yourself)** | QR kod oluşturma mantığı `TicketFactory` içinde, şifre özetleme `security.py` içinde, ortak CRUD işlemleri `BaseRepository` içinde merkezileştirilerek kod tekrarı önlenmiştir. |
| **KISS (Keep It Simple, Stupid)** | Harici bir yapay zeka API'si veya karmaşık mesaj kuyruğu (Kafka/RabbitMQ) yerine problem ölçeğine tam uygun çevrimdışı kural tabanlı puanlayıcı ve yerleşik FastAPI WebSockets tercih edilmiştir. |
| **YAGNI (You Aren't Gonna Need It)** | Gerçek banka entegrasyonu, dağıtık mikroservis orkestrasyonu veya kullanılmayan çoklu para birimi gibi gereksinim dışı karmaşıklıklar eklenmemiş; yalnızca proje kapsamındaki işlevler temiz biçimde uygulanmıştır. |
| **Low Coupling (Düşük Bağımlılık)** | Router katmanı alt sistemleri doğrudan bilmez, yalnızca `ReservationFacade` ile konuşur. Rezervasyon katmanı istemci soketlerini bilmez, yalnızca `SeatSubject.notify()` çağrısı yapar. |
| **High Cohesion (Yüksek Uyumluluk)** | İlgili sorumluluklar kendi modüllerinde toplanmıştır (`patterns/`, `repositories/`, `services/`, `routers/`, `frontend/src/components/`). Her modül içindeki metotlar ortak bir amaca hizmet eder. |

---

## 6. Uygulamanın Çalışabilirliği, Kalite ve Test Doğrulaması (%5)

* **Modülerlik ve Hata Yönetimi:** Tüm REST uç noktalarında standart HTTP durum kodları (`400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found`, `409 Conflict`, `402/400 Ödeme Reddi`) ve kullanıcı dostu Türkçe hata mesajları döndürülür.
* **Eşzamanlılık ve İşlem Güvenliği:** Rezervasyon akışında koltuklar önce veritabanında `UNIQUE(event_id, seat_code)` kısıtlamasıyla güvenceye alınır, ardından ödeme kontrol edilir; ödeme reddedilirse (`4000 0000 0000 0002`) işlem geri alınır (`rollback`).
* **Otomatik Test Paketi (`pytest`):** Temiz kurulumda **19 otomatik test** başarıyla geçmiştir. Ek olarak çakışan koltuklara yönelik **30 eşzamanlı istek** içeren canlı yarış (race condition) testinde yalnızca **1 isteğin** başarılı olduğu, kalan 29 isteğin güvenli biçimde reddedildiği doğrulanmıştır.
* **Performans Optimizasyonu:** Yönetici rezervasyon listesinde gereksiz işlem yükünü önlemek için QR görselleri toplu listede üretilmez; yalnızca bilet oluşturma veya detay görüntüleme anında üretilir.
* **Güncel Örnek Veri Yönetimi:** Örnek gösterim tarihleri sunucu başlangıcında kontrol edilir; geçmiş tarihli seanslar tam haftalar halinde ileri alınarak uygulamanın her zaman güncel görünmesi sağlanır.

---

## 7. Sonuç

**PerdeAI**, yalnızca çalışan bir sinema ve tiyatro rezervasyon uygulaması değil; **Katmanlı Mimari**, **5 farklı Tasarım Deseni**, **SOLID/DRY/KISS/YAGNI** ilkeleri, kapsamlı **UML modellemesi** ve **otomatik eşzamanlılık testleriyle** desteklenmiş sürdürülebilir bir yazılım mühendisliği ürünüdür.
