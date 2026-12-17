# Mehmet Emir Abacı — Görev ve İlerleme Takibi

- **E-posta:** `abacimehmetemir52@gmail.com`
- **Rol:** Ortak Geliştirici (Backend, Arayüz ve Testler)

---

## Yapılacak İşler

### 1. Aşama (Hedef: 17.12.2026)
- [x] `feature/rezervasyon-kurallari`: Rezervasyon saat çakışması ve ücret hesaplama kuralları + `parametrize` ve `hypothesis` testleri
- [x] `feature/flask-api-rezervasyon`: `/rezervasyonlar` GET & POST Flask API uç noktaları + `test_client` API testleri
- [x] `feature/api-hata-yonetimi`: API hata senaryoları (400/404/409) ve sınır durum testleri
- [x] `feature/github-sablonlari`: Issue hata raporu şablonu, PR kontrol listesi şablonu ve Dependabot yapılandırması

### 2. Aşama (Hedef: 24.12.2026)
- [ ] `feature/sqlite-rezervasyonlar`: `rezervasyonlar` SQLite tablosu ve çakışma sorguları + veritabanı testleri
- [ ] `feature/rezervasyon-sayfasi-formu`: Rezervasyon formu (`HTML`) ve listeleme sayfası + form POST testleri
- [ ] `feature/rezervasyon-iptal-guncelle`: `/rezervasyonlar/<id>` `PUT` & `DELETE` uç noktaları + testleri

### 3. Aşama (Hedef: 31.12.2026)
- [ ] `feature/playwright-rezervasyon-akisi`: Playwright ile gerçek tarayıcıda rezervasyon oluşturma, çakışma ve iptal E2E testleri
- [ ] `feature/indirim-ve-iptal-kurali`: Çoklu saat indirimi / iptal kuralları ve arama özelliği + testleri
- [ ] Ortak final test, kapsam kontrolü ve sözlü sınav hazırlığı

---

## Yapılan İşler

| Tarih | Branch | Yapılan İş | Yazılan Testler |
|---|---|---|---|
| 14.12.2026 | `main` | Kişisel görev planı oluşturuldu (`README_EMIR.md`) | — |
| 14.12.2026 | `feature/rezervasyon-kurallari` | Rezervasyon kuralları, çakışma kontrolü ve ücret hesabı eklendi (`spor_rezervasyon/rezervasyon.py`) | `tests/test_rezervasyon.py` (`parametrize`, `hypothesis`, hata testleri) |
| 15.12.2026 | `feature/flask-api-rezervasyon` | `/rezervasyonlar` GET/POST API uç noktaları, ortak doğrulama yardımcıları ve depo rezervasyon metotları eklendi (`rezervasyon_api.py`, `api_yardimcilari.py`, `depo.py`, `app.py`) | `tests/test_rezervasyon_api.py` (`test_client` GET, filtre, POST, 400/404/409 testleri) |
| 16.12.2026 | `feature/api-hata-yonetimi` | JSON 404/405 hata yakalayıcıları (`app.py`) ve `tarih`/`saha_id` sorgu doğrulaması (`rezervasyon_api.py`) eklendi | `tests/test_rezervasyon_api.py` (400 sorgu, 404/405 JSON hata testleri) |
| 17.12.2026 | `feature/github-sablonlari` | `.github/ISSUE_TEMPLATE/hata-raporu.yml`, `.github/pull_request_template.md` ve `.github/dependabot.yml` eklendi | `tests/test_rezervasyon_api.py` (JSON liste gövde `400` ve boşluklu tarih sorgu testleri) |
