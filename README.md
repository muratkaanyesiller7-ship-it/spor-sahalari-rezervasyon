# Spor Sahaları Rezervasyon Sistemi

![CI](https://github.com/muratkaanyesiller7-ship-it/spor-sahalari-rezervasyon/actions/workflows/ci.yml/badge.svg)

**Yazılım Kalite Güvencesi ve Testi** dersi kapsamında geliştirilen; Python, Flask, SQLite, pytest ve Playwright tabanlı **Spor Sahaları Rezervasyon Sistemi**.

## Takım Üyeleri ve Görev Takibi

Her ekip üyesinin yapılacak ve tamamlanan işleri ayrı dosyalarda takip edilir:

- **Murat Kaan Yeşiller** → [README_MURAT.md](README_MURAT.md)
- **Mehmet Emir Abacı** → [README_EMIR.md](README_EMIR.md)

## Teknoloji Yığını

- **Backend:** Python 3, Flask
- **Veritabanı:** SQLite (`sqlite3`)
- **Arayüz:** HTML (Jinja2 şablonları), CSS
- **Test & Kalite:** `pytest`, `pytest-cov`, `hypothesis`, `playwright`, `ruff`, `mypy`

## Proje Yol Haritası (3 Aşama)

| Aşama | Hedef Tarih | Kapsam |
|---|---|---|
| **1. Aşama** | 17.12.2026 | Proje kurulumu, saha & rezervasyon iş kuralları, ilk Flask JSON API, birim/API testleri, `ruff` ve `mypy` kontrolleri |
| **2. Aşama** | 24.12.2026 | SQLite kalıcı veritabanı, Jinja2 şablon kalıtımı ve CSS, HTML formlar, `PUT`/`DELETE` CRUD uç noktaları ve veritabanlı testler |
| **3. Aşama** | 31.12.2026 | Playwright uçtan uca (E2E) tarayıcı testleri, filtreleme & indirim/iptal kuralları, tam kapsam (`--cov-branch`) ve final teslimi |

## Kurulum

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Çalıştırma ve Testler

```bash
# Flask API sunucusunu başlatma (http://127.0.0.1:5000)
python -m spor_rezervasyon.app

# Birim ve API testleri
python -m pytest -v

# Dal kapsamı raporu (%100 zorunlu)
python -m pytest --cov

# Statik analiz ve tip kontrolü
python -m ruff check .
python -m ruff format --check .
python -m mypy .
```
