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

- **24.12.2026 (`feature/sqlite-entegrasyon-ve-rezervasyon-crud`):**
  - `SqliteDeposu` katmanını `app_olustur(db_yolu=...)` ile Flask uygulamasına bağladım ve güncelleme/silme SQL metotlarını ekledim (`spor_rezervasyon/app.py`, `spor_rezervasyon/veritabani.py`, `spor_rezervasyon/depo.py`).
  - Rezervasyon API'sine `PUT /rezervasyonlar/<id>` ve `DELETE /rezervasyonlar/<id>` uç noktalarını yazdım; güncellerken kendi saatiyle çakışma hatası vermemesini sağladım (`spor_rezervasyon/rezervasyon_api.py`).
  - SQLite kalıcılık testleri ile PUT/DELETE API testlerini ekledim (`tests/test_veritabani.py`, `tests/test_rezervasyon_api.py`).

- **25.12.2026 (`feature/rezervasyon-web-ve-playwright-e2e`):**
  - Tarayıcıdan rezervasyon listesi görmek, yeni rezervasyon eklemek ve iptal etmek için `rezervasyonlar.html` ve `rezervasyon_yeni.html` sayfalarını ekledim (`spor_rezervasyon/templates/`, `spor_rezervasyon/rezervasyon_api.py`).
  - Flask test istemcisiyle rezervasyon form, çakışma (409), XSS kaçışlama ve silme testlerini yazdım (`tests/test_rezervasyon_web.py`).
  - Playwright 101 ile SQLite veritabanlı canlı sunucu üzerinde gerçek Chromium tarayıcı E2E testlerini ekledim (`tests/test_tarayici_rezervasyon.py`).

- **26.12.2026 (`feature/playwright-rezervasyon-sinir-ve-akis-e2e`):**
  - Boş rezervasyon listesi mesajını, formdan menü bağlantılarıyla geri dönüşü ve saatlik ücrete göre toplam tutar hesaplamasını gerçek tarayıcıda doğruladım (`tests/test_tarayici_rezervasyon.py`).
  - Geçersiz takvim tarihi ve saha çalışma saatleri dışında kalan rezervasyon denemelerinde hata mesajlarının görünmesini ve seçili saha dahil tüm form girdilerinin korunmasını test ettim.
  - Tarayıcıdan yeni saha ekleyip hemen o sahaya rezervasyon oluşturma uçtan uca akışını ve `<script>` XSS metninin güvenli şekilde metin olarak görüntülenmesini Playwright ile doğruladım.
