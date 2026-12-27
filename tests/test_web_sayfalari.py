"""Jinja2 HTML şablonları, CSS ve XSS koruması için sayfa testleri."""

import pytest
from flask.testing import FlaskClient

from spor_rezervasyon.app import app_olustur


@pytest.fixture
def istemci() -> FlaskClient:
    """Her sayfa testi için başlangıç verili izole istemci döndürür."""
    return app_olustur(baslangic_verisi=True).test_client()


def test_web_sahalar_listesi(istemci: FlaskClient) -> None:
    yanit = istemci.get("/web")
    assert yanit.status_code == 200
    html = yanit.get_data(as_text=True)
    assert "Merkez Halı Saha" in html
    assert "/static/stil.css" in html
    assert "/web/sahalar/1" in html


def test_web_bos_depo_mesaji() -> None:
    bos_istemci = app_olustur(baslangic_verisi=False).test_client()
    yanit = bos_istemci.get("/web")
    assert yanit.status_code == 200
    assert "Henüz kayıtlı saha yok." in yanit.get_data(as_text=True)


def test_web_saha_detay_ve_404(istemci: FlaskClient) -> None:
    bulunan = istemci.get("/web/sahalar/2")
    assert bulunan.status_code == 200
    assert "<h1>Olimpik Basketbol Salonu</h1>" in bulunan.get_data(as_text=True)

    olmayan = istemci.get("/web/sahalar/999")
    assert olmayan.status_code == 404
    assert "Saha bulunamadı" in olmayan.get_data(as_text=True)


def test_web_statik_css_erisim(istemci: FlaskClient) -> None:
    yanit = istemci.get("/static/stil.css")
    assert yanit.status_code == 200
    assert "font-family" in yanit.get_data(as_text=True)


def test_web_saha_adinda_html_kacislanir(istemci: FlaskClient) -> None:
    post_yanit = istemci.post(
        "/sahalar",
        json={
            "ad": "<script>alert(1)</script>",
            "spor_turu": "futbol",
            "saatlik_ucret": 500.0,
        },
    )
    saha_id = post_yanit.get_json()["id"]
    html = istemci.get(f"/web/sahalar/{saha_id}").get_data(as_text=True)
    assert "<script>" not in html
    assert "&lt;script&gt;" in html


def test_web_pasif_saha_etiketi_gorunur(istemci: FlaskClient) -> None:
    post_yanit = istemci.post(
        "/sahalar",
        json={
            "ad": "Kapalı Kort",
            "spor_turu": "tenis",
            "saatlik_ucret": 400.0,
            "aktif": False,
        },
    )
    saha_id = post_yanit.get_json()["id"]
    liste_html = istemci.get("/web").get_data(as_text=True)
    detay_html = istemci.get(f"/web/sahalar/{saha_id}").get_data(as_text=True)
    assert "[Pasif]" in liste_html
    assert "Durum: Pasif" in detay_html
