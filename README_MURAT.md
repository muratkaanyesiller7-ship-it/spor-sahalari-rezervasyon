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

- **23.12.2026 (`feature/saha-crud-ve-web-formu`):**
  - Saha API'sine `PUT /sahalar/<id>` ve `DELETE /sahalar/<id>` uç noktalarını ekleyip depo metotlarını (`saha_guncelle`, `saha_sil`) yazdım (`spor_rezervasyon/saha_api.py`, `spor_rezervasyon/depo.py`).
  - Tarayıcıdan yeni saha eklemek için `/web/sahalar/yeni` formunu (`templates/saha_yeni.html`), menü bağlantısını ve detay sayfasına `Sil` düğmesini ekledim; hatalı girişte kullanıcının yazdığı alanların korunmasını sağladım.
  - Güncelleme, silme, form yönlendirme (302) ve hatalı form (400) testlerini ekledim (`tests/test_saha_api.py`, `tests/test_web_sayfalari.py`).

- **25.12.2026 (`feature/playwright-saha-e2e`):**
  - Playwright 101 ile gerçek Chromium tarayıcısında çalışan uçtan uca (E2E) saha testlerini yazdım (`tests/test_tarayici_saha.py`).
  - Ana sayfa, menü geçişleri, form doldurup saha ekleme, hatalı formda değer koruma ve `Sil` düğmesi akışlarını `expect` ile doğruladım.
  - CI içinde tarayıcı testlerinin çalışabilmesi için `requirements.txt` içine `playwright==1.66.0` ve `.github/workflows/ci.yml` içine Chromium kurulum adımını ekledim.

- **26.12.2026 (`feature/playwright-saha-detay-ve-hata-e2e`):**
  - Saha detay sayfasına geçiş, `"Sahalara dön"` bağlantısı ve olmayan saha için `404` HTML sayfası akışlarını gerçek tarayıcıda test ettim (`tests/test_tarayici_saha.py`).
  - `codegen` tarzı `get_by_role("textbox", ...)` seçicileriyle çalışma saatleri girilerek saha ekleme, hatalı açılış/kapanış saatinde hata mesajıyla birlikte tüm alanların korunması ve boş liste mesajını doğruladım.
  - SQLite veritabanlı canlı sunucu üzerinde saha ekleme, listeden detaya geçme ve silme kalıcılık akışını uçtan uca test ettim.
