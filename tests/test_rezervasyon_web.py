"""Rezervasyon web sayfaları, HTML formu ve XSS koruması testleri."""

import pytest
from flask.testing import FlaskClient

from spor_rezervasyon.app import app_olustur


@pytest.fixture
def istemci() -> FlaskClient:
    """Her web rezervasyon testi için başlangıç verili istemci döndürür."""
    return app_olustur(baslangic_verisi=True).test_client()


def test_web_rezervasyonlar_listesi_ve_bos_durum(istemci: FlaskClient) -> None:
    dolu = istemci.get("/web/rezervasyonlar")
    assert dolu.status_code == 200
    html = dolu.get_data(as_text=True)
    assert "Ahmet Yılmaz" in html
    assert "Rezervasyon ekle</a>" in html

    bos_istemci = app_olustur(baslangic_verisi=False).test_client()
    bos = bos_istemci.get("/web/rezervasyonlar")
    assert bos.status_code == 200
    assert "Henüz kayıtlı rezervasyon yok." in bos.get_data(as_text=True)


def test_web_rezervasyon_formu_ve_ekleme(istemci: FlaskClient) -> None:
    form_sayfasi = istemci.get("/web/rezervasyonlar/yeni")
    assert form_sayfasi.status_code == 200
    assert '<input name="musteri_adi"' in form_sayfasi.get_data(as_text=True)

    ekleme = istemci.post(
        "/web/rezervasyonlar/yeni",
        data={
            "saha_id": "2",
            "musteri_adi": "Zeynep Ak",
            "tarih": "2026-12-26",
            "baslangic_saati": "14",
            "bitis_saati": "16",
        },
        follow_redirects=True,
    )
    assert ekleme.status_code == 200
    html = ekleme.get_data(as_text=True)
    assert "Zeynep Ak" in html
    assert "1300.0 TL" in html


def test_web_rezervasyon_hatali_formlar_girdiyi_korur(istemci: FlaskClient) -> None:
    harf_saat = istemci.post(
        "/web/rezervasyonlar/yeni",
        data={
            "saha_id": "2",
            "musteri_adi": "Ali Can",
            "tarih": "2026-12-26",
            "baslangic_saati": "on",
            "bitis_saati": "12",
        },
    )
    assert harf_saat.status_code == 400
    assert "Başlangıç saati tam sayı olmalıdır." in harf_saat.get_data(as_text=True)
    assert 'value="Ali Can"' in harf_saat.get_data(as_text=True)

    olmayan_saha = istemci.post(
        "/web/rezervasyonlar/yeni",
        data={
            "saha_id": "9999",
            "musteri_adi": "Ali Can",
            "tarih": "2026-12-26",
            "baslangic_saati": "10",
            "bitis_saati": "12",
        },
    )
    assert olmayan_saha.status_code == 404
    assert "Belirtilen saha bulunamadı." in olmayan_saha.get_data(as_text=True)

    cakisma = istemci.post(
        "/web/rezervasyonlar/yeni",
        data={
            "saha_id": "1",
            "musteri_adi": "Ayşe Kaya",
            "tarih": "2026-12-20",
            "baslangic_saati": "19",
            "bitis_saati": "21",
        },
    )
    assert cakisma.status_code == 409
    assert "başka bir rezervasyon var" in cakisma.get_data(as_text=True)


def test_web_rezervasyon_xss_kacislama_ve_silme(istemci: FlaskClient) -> None:
    ekle = istemci.post(
        "/web/rezervasyonlar/yeni",
        data={
            "saha_id": "2",
            "musteri_adi": "<script>alert(1)</script>",
            "tarih": "2026-12-27",
            "baslangic_saati": "10",
            "bitis_saati": "12",
        },
        follow_redirects=True,
    )
    html = ekle.get_data(as_text=True)
    assert "<script>" not in html
    assert "&lt;script&gt;" in html

    sil = istemci.post("/web/rezervasyonlar/2/sil", follow_redirects=True)
    assert sil.status_code == 200
    assert "&lt;script&gt;" not in sil.get_data(as_text=True)

    olmayan_sil = istemci.post("/web/rezervasyonlar/9999/sil")
    assert olmayan_sil.status_code == 404
