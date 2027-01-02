# Murat Kaan Yeşiller - Yaptığım İşler

E-posta: muratkaanyesiller7@gmail.com

## Şimdiye Kadar Neler Yaptım?

- **14.12.2026 (`main` ve `feature/saha-modeli`):**
  - GitHub reposunu açtım, `.gitignore`, `ruff.toml` ve temel proje dosyalarını oluşturdum.
  - Spor sahaları için saha oluşturma ve doğrulama fonksiyonlarını yazdım (`spor_rezervasyon/saha.py`).
  - Saha adı uzunluğu, spor türü, saatlik ücret ve açılış-kapanış saatleri için birim testleri ekledim (`tests/test_saha.py`).

- **15.12.2026 (`feature/flask-api-sahalar`):**
  - Flask uygulamasını başlattım ve verileri şimdilik bellekte tutacak yapıyı kurdum (`spor_rezervasyon/app.py`, `spor_rezervasyon/depo.py`).
  - Sahaları listeleme, spor türüne göre filtreleme, tek saha getirme ve yeni saha ekleme uç noktalarını (`/sahalar`) yazdım (`spor_rezervasyon/saha_api.py`).
  - Flask test istemcisiyle GET, POST ve hatalı veri (400/404) testlerini yazdım (`tests/test_saha_api.py`).

- **16.12.2026 (`feature/statik-analiz-ve-kapsam`):**
  - Kodda eksik satır veya dal kalmasın diye `pyproject.toml` içine kapsam ayarlarını ekledim, `.gitignore` dosyasına `.hypothesis/` klasörünü koydum.
  - Türkçe karakterlerin JSON çıktısında düzgün görünmesi ve pasif saha ekleme durumları için testler ekledim (`tests/test_saha_api.py`).
  - Tüm dosyaları `ruff` ve `mypy` ile kontrol ettim.

- **17.12.2026 (`feature/ci-workflow`, `feature/saha-aktif-filtresi` ve `feature/ci-surum-ortami`):**
  - `requirements.txt` içindeki paket sürümlerini sabitledim ve `.github/workflows/ci.yml` dosyasını ekleyip GitHub Actions üzerinde `ruff`, `mypy` ve `pytest` kontrollerini çalıştırdım.
  - `GET /sahalar` uç noktasına `?aktif=true/false` sorgu filtresini ve testlerini ekledim (`spor_rezervasyon/saha_api.py`, `tests/test_saha_api.py`).
  - `CI` dosyasına sürüm etiketi (`v*`) ile çalışan `yayin` işini ve `README.md` üzerine CI rozetini ekledim.

- **21.12.2026 (`feature/web-saha-sayfalari`):**
  - Tarayıcıda sahaları listelemek ve detaylarını görmek için `base.html` şablon kalıtımıyla Jinja2 HTML sayfalarını ve `static/stil.css` dosyasını ekledim (`spor_rezervasyon/templates/`, `spor_rezervasyon/static/`, `spor_rezervasyon/saha_api.py`).
  - Sayfa testleri, `404` HTML sayfası testi ve `<script>` XSS kaçışlama testini yazdım (`tests/test_web_sayfalari.py`).

- **27.12.2026 (`feature/saha-crud-ve-form`):**
  - `/sahalar/<id>` için `PUT` (güncelleme) ve `DELETE` (silme) uç noktalarını ekledim (`spor_rezervasyon/saha_api.py`, `tests/test_saha_api.py`).
  - Tarayıcıdan yeni saha eklemek için HTML form sayfasını (`/web/sahalar/yeni`) ve 302 yönlendirme / 400 hata testlerini yazdım (`spor_rezervasyon/templates/yeni_saha.html`, `tests/test_web_sayfalari.py`).

- **31.12.2026 (`feature/saha-navigasyon-ve-playwright`):**
  - Üst menüyü sahalar ve rezervasyonlar arasında geçiş yapacak şekilde genişlettim, `/web` sayfasına spor türü filtresi ve detay sayfasına `Sahayı Sil` butonu ekledim (`base.html`, `sahalar.html`, `saha_detay.html`, `saha_api.py`).
  - CI akışına Playwright Chromium kurulumunu ekledim (`.github/workflows/ci.yml`, `requirements.txt`) ve saha akışları için gerçek tarayıcı E2E testlerini yazdım (`tests/test_playwright_sahalar.py`).

- **02.01.2027 (`feature/sqlite-canli-baglanti`):**
  - Canlı uygulamayı `spor_sahalari.db` SQLite dosyasına bağlayacak `veritabani_yolu` desteğini ve `saha_api` güncelleme/silme çağrılarını ekledim (`spor_rezervasyon/app.py`, `spor_rezervasyon/api_yardimcilari.py`, `spor_rezervasyon/saha_api.py`).
  - Yeniden başlatma sonrasında verilerin kalıcı kaldığını doğrulayan Flask + SQLite entegrasyon testini ekledim (`tests/test_veritabani.py`).
  - `gunicorn ... app:app` için kök dizine SQLite kullanan `app.py` giriş noktasını ekledim (`feature/yayin-app-hazirligi`).
  - Web arayüzünü `Aganigi` markası ve modern kart/form CSS tasarımıyla güncelledim (`feature/aganigi-arayuz`, `spor_rezervasyon/static/stil.css`, `spor_rezervasyon/templates/`).
  - Saha detay sayfasında o sahaya ait rezervasyonları ve `+ Rezervasyon Yap` kısayolunu gösterdim (`feature/saha-detay-ve-playwright-testleri`, `spor_rezervasyon/saha_api.py`, `spor_rezervasyon/templates/saha_detay.html`).
  - Menü geçişleri, aktif rezervasyonlu saha silme uyarısı ve SQLite kalıcılığı için ek Playwright E2E, API ve sayfa testleri ekledim (`tests/test_playwright_sahalar.py`, `tests/test_web_sayfalari.py`, `tests/test_saha_api.py`).
