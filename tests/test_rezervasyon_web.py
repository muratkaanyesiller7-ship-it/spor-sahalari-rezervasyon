"""Rezervasyon HTML sayfaları ve formu için testler."""

import pytest
from flask.testing import FlaskClient

from spor_rezervasyon.app import app_olustur


@pytest.fixture
def istemci() -> FlaskClient:
    """Her rezervasyon web testi için izole test istemcisi üretir."""
    return app_olustur(baslangic_verisi=True).test_client()


def test_web_rezervasyonlar_listesi_ve_bos_durum(istemci: FlaskClient) -> None:
    yanit = istemci.get("/web/rezervasyonlar")
    assert yanit.status_code == 200
    html = yanit.get_data(as_text=True)
    assert "Emir Abacı" in html
    assert "Merkez Halı Saha" in html
    assert "+ Yeni Rezervasyon" in html

    bos_istemci = app_olustur(baslangic_verisi=False).test_client()
    bos_html = bos_istemci.get("/web/rezervasyonlar").get_data(as_text=True)
    assert "Henüz rezervasyon yok." in bos_html


def test_web_yeni_rezervasyon_formu_ve_kaydet(istemci: FlaskClient) -> None:
    form_sayfasi = istemci.get("/web/rezervasyonlar/yeni")
    assert form_sayfasi.status_code == 200
    assert '<input name="musteri_adi"' in form_sayfasi.get_data(as_text=True)

    form = {
        "saha_id": "2",
        "musteri_adi": "Zeynep Demir",
        "tarih": "2026-12-23",
        "baslangic_saati": "15",
        "bitis_saati": "17",
    }
    post_yanit = istemci.post("/web/rezervasyonlar/yeni", data=form)
    assert post_yanit.status_code == 302
    assert post_yanit.headers["Location"] == "/web/rezervasyonlar"

    takip = istemci.post(
        "/web/rezervasyonlar/yeni",
        data={**form, "baslangic_saati": "17", "bitis_saati": "19"},
        follow_redirects=True,
    )
    assert takip.status_code == 200
    assert "Zeynep Demir" in takip.get_data(as_text=True)


def test_web_rezervasyon_formu_hatali_durumlar(istemci: FlaskClient) -> None:
    olmayan_saha = istemci.post(
        "/web/rezervasyonlar/yeni",
        data={
            "saha_id": "99",
            "musteri_adi": "Ali",
            "tarih": "2026-12-20",
            "baslangic_saati": "10",
            "bitis_saati": "12",
        },
    )
    assert olmayan_saha.status_code == 404
    assert "Belirtilen saha bulunamadı" in olmayan_saha.get_data(as_text=True)

    cakisma = istemci.post(
        "/web/rezervasyonlar/yeni",
        data={
            "saha_id": "1",
            "musteri_adi": "Mehmet",
            "tarih": "2026-12-20",
            "baslangic_saati": "19",
            "bitis_saati": "21",
        },
    )
    assert cakisma.status_code == 409
    cakisma_html = cakisma.get_data(as_text=True)
    assert "başka bir rezervasyon var" in cakisma_html
    assert 'value="Mehmet"' in cakisma_html

    gecersiz_saat = istemci.post(
        "/web/rezervasyonlar/yeni",
        data={
            "saha_id": "1",
            "musteri_adi": "Ayşe",
            "tarih": "2026-12-20",
            "baslangic_saati": "on",
            "bitis_saati": "12",
        },
    )
    assert gecersiz_saat.status_code == 400
    assert "tam sayı olmalıdır" in gecersiz_saat.get_data(as_text=True)


def test_web_rezervasyon_musteri_adinda_html_kacislanir(
    istemci: FlaskClient,
) -> None:
    istemci.post(
        "/web/rezervasyonlar/yeni",
        data={
            "saha_id": "2",
            "musteri_adi": "<script>alert(1)</script>",
            "tarih": "2026-12-24",
            "baslangic_saati": "12",
            "bitis_saati": "14",
        },
    )
    istemci.delete("/rezervasyonlar/1")
    html = istemci.get("/web/rezervasyonlar").get_data(as_text=True)
    assert "<script>" not in html
    assert "&lt;script&gt;" in html
    assert "[İptal]" in html


def test_web_rezervasyon_filtreleri_ve_iptal_formu(istemci: FlaskClient) -> None:
    tarihli = istemci.get("/web/rezervasyonlar?tarih=2026-12-20&musteri=Emir")
    assert tarihli.status_code == 200
    assert "Emir Abacı" in tarihli.get_data(as_text=True)

    bos = istemci.get("/web/rezervasyonlar?musteri=OlmayanMusteri")
    assert bos.status_code == 200
    assert "Henüz rezervasyon yok." in bos.get_data(as_text=True)

    hatali = istemci.get("/web/rezervasyonlar?tarih=20-12-2026")
    assert hatali.status_code == 400
    assert "Geçersiz takvim tarihi girildi." in hatali.get_data(as_text=True)

    iptal = istemci.post("/web/rezervasyonlar/1/iptal")
    assert iptal.status_code == 302
    assert iptal.headers["Location"].endswith("/web/rezervasyonlar")
    assert "[İptal]" in istemci.get("/web/rezervasyonlar").get_data(as_text=True)

    yok = istemci.post("/web/rezervasyonlar/999/iptal")
    assert yok.status_code == 404
    assert "Rezervasyon bulunamadı" in yok.get_data(as_text=True)
