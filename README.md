# Spor Sahaları Rezervasyon Sistemi

![CI](https://github.com/muratkaanyesiller7-ship-it/spor-sahalari-rezervasyon/actions/workflows/ci.yml/badge.svg)

Yazılım Kalite Güvencesi ve Testi dersi için yaptığımız proje.

- Murat Kaan Yeşiller: [README_MURAT.md](README_MURAT.md)
- Mehmet Emir Abacı: [README_EMIR.md](README_EMIR.md)

## Kurulum ve Çalıştırma

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m spor_rezervasyon.app
```

## Testler

```powershell
python -m pytest --cov
python -m ruff check .
python -m mypy .
```
