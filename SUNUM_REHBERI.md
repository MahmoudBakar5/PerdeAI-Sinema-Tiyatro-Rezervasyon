# PerdeAI — Proje Sunumu ve Savunma Rehberi (%10)

Bu rehber, *Yazılım Tasarımı ve Mimarisi* dersi sunumunda jüri/öğretim üyesinden gelebilecek en kritik 10 teknik soruya net, kendinden emin ve doğrudan proje koduna dayalı yanıtlar vermen için hazırlanmıştır.

---

## 1. Sunum Akışı (Önerilen 5 Dakikalık Demo Planı)

1. **Giriş ve Problem (30 sn):** Çift rezervasyon, manuel koltuk arama zorluğu ve bakımı zor monolitik yapılara çözüm olarak **PerdeAI**'yi tanıt.
2. **Mimari ve 5 Tasarım Deseni (1.5 dk):** `PROJE_RAPORU.md` içindeki UML Class Diagram üzerinden **Katmanlı Mimari + Repository** yapısını ve **Singleton, Strategy, Factory Method, Observer, Facade** desenlerini kısaca açıkla.
3. **Canlı Demo (2 dk):**
   * `admin` / `a12345` ile giriş yap, Yönetim Panelindeki Recharts grafiklerini göster, üst bardan **Müşteri Ekranı**na geç.
   * AI Öneri çubuğuna *"komedi tiyatrosu"* yaz, gerekçeli öneriyi göster.
   * Bir gösterimi aç, **Akıllı Koltuk Seçici**de önce *En İyi Görüş Açısı* sonra *En Ekonomik* stratejisini değiştirerek farkı göster.
   * İkinci bir sekme açıp canlı **WebSocket** güncellemesini göster; önce reddedilen kart (`4000 0000 0000 0002`) ile rollback'i, sonra onaylanan kart (`4242 4242 4242 4242`) ile QR bileti oluştur.
   * Kodu Yönetim Panelinde **Check-in** yap, ikinci kez deneyerek reddedildiğini göster.
4. **Test Kanıtı (30 sn):** Terminalde `python -m pytest` çalıştırarak 19 testin geçtiğini göster.

---

## 2. Hocanın Sorabileceği En Kritik 10 Savunma Sorusu ve Cevapları

### Soru 1: Neden Mikroservis değil de Katmanlı Mimari (Layered Architecture) seçtin?
> **Cevap:** "Proje kapsamımız tek bir domain olan sinema/tiyatro rezervasyonuna odaklanıyor. Mikroservis seçseydik dağıtık işlem yönetimi (distributed transaction), servisler arası ağ gecikmesi ve ekstra altyapı karmaşıklığı getirerek **KISS** ve **YAGNI** ilkelerini ihlal etmiş olurduk. **Katmanlı Mimari + Repository Deseni**, sunum, API, iş mantığı ve veritabanı katmanlarını temizce ayırarak düşük bağımlılık (**Low Coupling**) ve kolay test edilebilirlik sağladı."

### Soru 2: Strategy desenini projede tam olarak nerede ve neden kullandın?
> **Cevap:** "Strategy desenini iki kritik noktada kullandım: Birincisi koltuk fiyatlandırmasında (`StandardPricing`, `VIPPricing`, `BalconyPricing`), ikincisi akıllı koltuk seçiminde (`OptimalCenterStrategy` ve `EconomicSeatStrategy`). Eğer bunları `if/elif` ile yazsaydım, yarın sisteme *Öğrenci İndirimi* veya *Grup İndirimi* eklemek istediğimizde mevcut rezervasyon sınıfını değiştirmemiz gerekecekti. Strategy sayesinde mevcut kodu değiştirmeden yeni sınıf ekleyebiliyoruz — bu doğrudan **Open/Closed (OCP)** ilkesini sağlıyor."

### Soru 3: Observer desenini neden kullandın? WebSocket'i doğrudan rezervasyon fonksiyonunun içine yazamaz mıydın?
> **Cevap:** "Yazabilirdik ama o zaman rezervasyon iş mantığı doğrudan WebSocket bağlantılarıyla sıkı bağımlı (**High Coupling**) olurdu ve **Tek Sorumluluk (SRP)** bozulurdu. Observer deseninde `ReservationFacade` yalnızca `SeatSubject.notify()` çağırır; karşıda kaç WebSocket istemcisi olduğunu bilmez. Yarın rezervasyon sonrası e-posta veya SMS göndermek istersek sadece yeni bir `EmailObserver` ekleyip abone etmemiz yeterli olur."

### Soru 4: Facade deseninin buradaki rolü nedir?
> **Cevap:** "Bir bilet satın alma işlemi 6 adımlı karmaşık bir süreçtir: koltuk uygunluğu, fiyat stratejisi, veritabanında koltuğu kilitleme, ödeme doğrulaması, `TicketFactory` ile QR bilet üretimi ve `SeatSubject` ile canlı bildirim. `ReservationFacade`, bu alt sistemlerin koordinasyonunu tek bir metodun arkasına gizleyerek router katmanını sadeleştirir ve bağımlılığı azaltır."

### Soru 5: Factory Method desenini neden tercih ettin?
> **Cevap:** "Sistemimiz hem **Sinema** hem **Tiyatro** gösterimlerini destekliyor. Sinema ve tiyatro biletlerinin etiketleri, salon/sahne bilgileri ve QR içerik formatları farklılaşabiliyor. `TicketFactory` nesne üretim sorumluluğunu tek bir merkezde toplayarak istemci kodunu somut sınıflardan (`CinemaTicket`, `TheatreTicket`) soyutlar ve **DRY** ilkesini korur."

### Soru 6: Aynı koltuğu aynı anda iki kişi almaya çalışırsa sistemin nasıl davranıyor?
> **Cevap:** "İki katmanlı koruma var: Birincisi veritabanı seviyesinde `Booking` tablosundaki `UNIQUE(event_id, seat_code)` kısıtlamasıdır. İkincisi ise işlem sırasıdır — ödeme, koltuk veritabanında güvenceye alındıktan sonra alınır ve ödeme reddedilirse işlem geri alınır (`rollback`). Bunu 30 eşzamanlı istekle canlı yarış (race condition) testine soktuk; yalnızca 1 istek başarılı oldu, diğer 29 istek `409 Conflict` ile güvenli biçimde reddedildi."

### Soru 7: "Akıllı Öneri" (AI) kısmında ChatGPT/LLM mi kullandın?
> **Cevap:** "Hayır, harici bir dil modeli veya API anahtarı kullanmadım; bunun yerine tamamen çevrimdışı çalışan **kural ve içerik tabanlı bir puanlama motoru** geliştirdim. Kullanıcının Türkçe yazdığı anahtar kelimeleri (tür, kategori, bütçe, puan) ve önceki rezervasyon geçmişini analiz ederek her gösterime puan veriyor ve önerisinin gerekçesini açıklıyor. Bu tercih projeyi internet/API bağımlılığından kurtarıp **KISS** ilkesine uygun hale getirdi."

### Soru 8: SOLID ilkelerinden Dependency Inversion (DIP) ilkesini kodunda nerede görebiliriz?
> **Cevap:** "Üst seviye `ReservationFacade` sınıfımız somut SQL sorgularına veya somut fiyat/koltuk sınıflarına doğrudan bağımlı değildir; `BaseRepository`, `PricingStrategy`, `SeatSelectionStrategy` ve `SeatObserver` soyut arayüzlerine bağımlıdır. Böylece veritabanı katmanını SQLite'tan PostgreSQL'e taşısak veya yeni bir strateji eklesek üst seviye iş mantığımız değişmez."

### Soru 9: Şifreleri ve Yönetici Panelini nasıl korudun?
> **Cevap:** "Şifreler veritabanında kesinlikle düz metin saklanmıyor; her kullanıcı için benzersiz tuz (salt) üretilip **PBKDF2-HMAC-SHA256** ile özetleniyor. Giriş sonrasında üretilen oturum token'ı tüm `/api/admin/*` uç noktalarında `verify_admin` bağımlılığı ile doğrulanıyor; yetkisiz müşteri istekleri `403 Forbidden` ile reddediliyor."

### Soru 10: Performans veya gerçek hayat senaryosu için yaptığın özel bir tasarım iyileştirmesi var mı?
> **Cevap:** "İki önemli iyileştirme yaptım: Birincisi, yönetici panelindeki tüm rezervasyonlar listelenirken her satır için gereksiz yere QR görseli üretilmiyor; QR yalnızca bilet oluşturma veya detay görüntüleme anında üretiliyor. İkincisi, müşteri biletini iptal ettiğinde koltuklar silinip `Observer` üzerinden tüm tarayıcılarda anında tekrar yeşile/boşa düşüyor."
