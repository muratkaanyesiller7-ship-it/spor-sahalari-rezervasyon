# Murat Kaan Yeşiller — Görev ve İlerleme Takibi

- **E-posta:** `muratkaanyesiller7@gmail.com`
- **Rol:** Ortak Geliştirici (Backend, Arayüz ve Testler)

---

## Yapılacak İşler

### 1. Aşama (Hedef: 17.12.2026)
- [x] Ortak proje deposunun (`main`) ve kurulum dosyalarının hazırlanması
- [x] `feature/saha-modeli`: Saha oluşturma ve veri doğrulama kuralları + sınır değer / `pytest.raises` / `pytest.approx` testleri
- [x] `feature/flask-api-sahalar`: `/sahalar` GET & POST Flask API uç noktaları + `test_client` API testleri
- [x] `feature/statik-analiz-ve-kapsam`: `ruff` ve `mypy` kontrollerinin doğrulanması, dal kapsamı eksiklerinin kapatılması
- [x] `feature/ci-workflow`: Sabitlenmiş `requirements.txt`, `.github/workflows/ci.yml` (`ruff`, `mypy`, `pytest --cov`) ve CI rozeti

### 2. Aşama (Hedef: 24.12.2026)
- [ ] `feature/sqlite-sahalar`: SQLite bağlantı yönetimi ve `sahalar` tablosu + `tmp_path` veritabanı testleri
- [ ] `feature/sablon-kalitimi-ve-css`: `base.html`, `style.css`, `url_for` ve saha listesi şablonu + şablon testleri
- [ ] `feature/saha-guncelle-sil`: `/sahalar/<id>` `PUT` & `DELETE` uç noktaları ve saha yönetim testleri

### 3. Aşama (Hedef: 31.12.2026)
- [ ] `feature/playwright-saha-akisi`: Playwright ile gerçek tarayıcıda saha listeleme ve ekleme E2E testleri
- [ ] `feature/saha-filtre-ve-doluluk`: Spor türüne/duruma göre saha filtreleme ve müsaitlik görünümü + testleri
- [ ] Ortak final test, kapsam kontrolü ve sözlü sınav hazırlığı

---

## Yapılan İşler

| Tarih | Branch | Yapılan İş | Yazılan Testler |
|---|---|---|---|
| 14.12.2026 | `main` | Proje iskeleti, `.gitignore`, `ruff.toml`, `README` dosyaları oluşturuldu | — |
| 14.12.2026 | `feature/saha-modeli` | `Saha` veri modeli ve doğrulama kuralları eklendi (`spor_rezervasyon/saha.py`) | `tests/test_saha.py` (sınır değer, `pytest.raises`, `pytest.approx`) |
| 15.12.2026 | `feature/flask-api-sahalar` | Flask uygulaması, bellek deposu ve `/sahalar` GET/POST API uç noktaları eklendi (`spor_rezervasyon/app.py`, `depo.py`, `saha_api.py`) | `tests/test_saha_api.py` (`test_client` GET, filtre, POST, 400/404 testleri) |
| 16.12.2026 | `feature/statik-analiz-ve-kapsam` | `.gitignore` `.hypothesis/` eklendi, `pyproject.toml` içinde `%100` dal kapsamı zorunluluğu tanımlandı, `ruff` ve `mypy` tam doğrulandı | `tests/test_saha_api.py` (UTF-8 Türkçe JSON, pasif saha, liste gövde testleri) |
| 17.12.2026 | `feature/ci-workflow` | `requirements.txt` sürümleri sabitlendi, GitHub Actions `.github/workflows/ci.yml` ve `README.md` CI rozeti ile sunucu çalıştırma rehberi eklendi | CI üzerinde `ruff`, `mypy` ve 108 `pytest` (%100 dal kapsamı) otomasyonu |
