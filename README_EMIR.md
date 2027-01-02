# Mehmet Emir Abacı - Yaptığım İşler

E-posta: abacimehmetemir52@gmail.com

## Şimdiye Kadar Neler Yaptım?

- **14.12.2026 (`feature/rezervasyon-kurallari`):**
  - Rezervasyon oluşturma, saat çakışması kontrolü, tarih doğrulama ve ücret hesaplama fonksiyonlarını yazdım (`spor_rezervasyon/rezervasyon.py`).
  - Farklı saat aralıkları için `parametrize` testleri ve `hypothesis` ile rastgele girdi testleri ekledim (`tests/test_rezervasyon.py`).

- **15.12.2026 (`feature/flask-api-rezervasyon`):**
  - JSON isteklerini okumak için yardımcı fonksiyonlar (`spor_rezervasyon/api_yardimcilari.py`) ve depoya rezervasyon ekleme/listeleme metotlarını yazdım.
  - `/rezervasyonlar` GET ve POST uç noktalarını ekledim; çakışan saat gelirse 409, saha yoksa 404 döndürdüm (`spor_rezervasyon/rezervasyon_api.py`).
  - Flask test istemcisiyle rezervasyon oluşturma, filtreleme ve hata testlerini yazdım (`tests/test_rezervasyon_api.py`).

- **16.12.2026 (`feature/api-hata-yonetimi`):**
  - Olmayan bir adres veya yanlış HTTP metodu gelince HTML yerine JSON 404 ve 405 hatası dönmesini sağladım (`spor_rezervasyon/app.py`).
  - `GET /rezervasyonlar` için `saha_id` ve `tarih` sorgu parametrelerinin kontrolünü ekleyip testlerini yazdım (`tests/test_rezervasyon_api.py`).

- **17.12.2026 (`main`, `feature/github-sablonlari` ve `feature/rezervasyon-musteri-filtresi`):**
  - Rezervasyon POST isteğine yanlışlıkla liste gönderilmesi ve boşluklu tarih sorgusu için ek testler yazdım (`tests/test_rezervasyon_api.py`).
  - GitHub için hata raporu şablonu, PR kontrol listesi şablonu ve haftalık paket kontrolü için Dependabot dosyasını ekledim (`.github/`).
  - `GET /rezervasyonlar` uç noktasına `?musteri=` arama filtresini ve testlerini ekledim (`spor_rezervasyon/rezervasyon_api.py`, `tests/test_rezervasyon_api.py`).

- **21.12.2026 (`feature/sqlite-veritabani`):**
  - Verileri kalıcı tutmak için SQLite bağlantı, tablo oluşturma ve sorgulama modülünü yazdım (`spor_rezervasyon/veritabani.py`).
  - `tmp_path` geçici veritabanı dosyalarıyla kalıcılık ve filtreleme testlerini ekledim (`tests/test_veritabani.py`).

- **27.12.2026 (`feature/rezervasyon-crud-ve-web`):**
  - `/rezervasyonlar/<id>` için `PUT` (saat güncelleme) ve `DELETE` (iptal etme) uç noktalarını ve testlerini ekledim (`spor_rezervasyon/rezervasyon_api.py`, `tests/test_rezervasyon_api.py`).
  - Rezervasyon listeleme ve yeni rezervasyon HTML formu sayfalarını (`/web/rezervasyonlar`, `/web/rezervasyonlar/yeni`) ve form/XSS testlerini yazdım (`spor_rezervasyon/templates/`, `tests/test_rezervasyon_web.py`).
- **31.12.2026 (`feature/sqlite-crud-ve-rezervasyon-playwright`):**
  - `VeriDeposu` ve `SqliteDeposu` için saha ve rezervasyon güncelleme/silme/iptal metotlarını ekledim, başlangıç müşteri adını `Emir Abacı` yaptım (`spor_rezervasyon/depo.py`, `spor_rezervasyon/veritabani.py`).
  - Rezervasyon listesi sayfasına tarih ve müşteri arama filtresi ile satır içi iptal butonu ekledim (`spor_rezervasyon/rezervasyon_api.py`, `spor_rezervasyon/templates/rezervasyonlar.html`).
  - Rezervasyon web akışları için Playwright tarayıcı testlerini ve ek veritabanı/web testlerini ekledim (`tests/test_playwright_rezervasyon.py`, `tests/test_veritabani.py`, `tests/test_rezervasyon_web.py`).

- **02.01.2027 (`feature/sqlite-silme-ve-rezervasyon-playwright`):**
  - Rezervasyonu iptal edilen sahanın SQLite yabancı anahtar hatası vermeden silinebilmesi için `saha_sil` metotlarını güncelledim (`spor_rezervasyon/veritabani.py`, `spor_rezervasyon/depo.py`).
  - Olmayan rezervasyon iptalinde 404 sayfasında doğru mesajın görünmesini sağladım (`spor_rezervasyon/rezervasyon_api.py`, `spor_rezervasyon/templates/bulunamadi.html`).
  - Menü geçişleri, geçersiz tarih filtresi uyarısı, SQLite üzerinde iptal sonrası saha silme E2E senaryosu ve ek API/veritabanı testlerini yazdım (`tests/test_playwright_rezervasyon.py`, `tests/test_veritabani.py`, `tests/test_rezervasyon_api.py`, `tests/test_rezervasyon_web.py`).
