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
    assert "Aganigi" in html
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


def test_web_yeni_saha_form_sayfasi(istemci: FlaskClient) -> None:
    yanit = istemci.get("/web/sahalar/yeni")
    assert yanit.status_code == 200
    html = yanit.get_data(as_text=True)
    assert '<input name="ad"' in html
    assert "+ Yeni Saha Ekle" in istemci.get("/web").get_data(as_text=True)


def test_web_formla_saha_ekle_yonlendirir(istemci: FlaskClient) -> None:
    form = {
        "ad": "Mahalle Voleybol Sahası",
        "spor_turu": "voleybol",
        "saatlik_ucret": "480",
        "acilis_saati": "9",
        "kapanis_saati": "22",
    }
    yanit = istemci.post("/web/sahalar/yeni", data=form)
    assert yanit.status_code == 302
    assert yanit.headers["Location"].startswith("/web/sahalar/")

    takip = istemci.post("/web/sahalar/yeni", data=form, follow_redirects=True)
    assert takip.status_code == 200
    assert "<h1>Mahalle Voleybol Sahası</h1>" in takip.get_data(as_text=True)


@pytest.mark.parametrize(
    ("form", "beklenen_hata"),
    [
        (
            {
                "ad": "A",
                "spor_turu": "futbol",
                "saatlik_ucret": "500",
                "acilis_saati": "8",
                "kapanis_saati": "23",
            },
            "3 ile 60",
        ),
        (
            {
                "ad": "Geçerli Saha",
                "spor_turu": "futbol",
                "saatlik_ucret": "abc",
                "acilis_saati": "8",
                "kapanis_saati": "23",
            },
            "sayı olmalıdır",
        ),
        (
            {
                "ad": "Geçerli Saha",
                "spor_turu": "futbol",
                "saatlik_ucret": "500",
                "acilis_saati": "sekiz",
                "kapanis_saati": "23",
            },
            "tam sayı olmalıdır",
        ),
    ],
)
def test_web_form_hatali_veride_400_ve_degeri_korur(
    istemci: FlaskClient,
    form: dict[str, str],
    beklenen_hata: str,
) -> None:
    yanit = istemci.post("/web/sahalar/yeni", data=form)
    assert yanit.status_code == 400
    html = yanit.get_data(as_text=True)
    assert beklenen_hata in html
    assert form["ad"] in html


def test_web_spor_turu_filtresi_ve_ortak_menu(istemci: FlaskClient) -> None:
    yanit = istemci.get("/web?spor_turu=tenis")
    assert yanit.status_code == 200
    html = yanit.get_data(as_text=True)
    assert "Açık Tenis Kortu" in html
    assert "Merkez Halı Saha" not in html
    assert "Rezervasyonlar" in html
    assert "+ Saha Ekle" in html


def test_web_saha_sil_basarili_ve_hatalar(istemci: FlaskClient) -> None:
    silinen = istemci.post("/web/sahalar/3/sil")
    assert silinen.status_code == 302
    assert silinen.headers["Location"] == "/web"
    assert "Açık Tenis Kortu" not in istemci.get("/web").get_data(as_text=True)

    olmayan = istemci.post("/web/sahalar/999/sil")
    assert olmayan.status_code == 404

    cakisan = istemci.post("/web/sahalar/1/sil")
    assert cakisan.status_code == 409
    assert "Aktif rezervasyonu" in cakisan.get_data(as_text=True)


def test_web_saha_detayinda_rezervasyonlar_ve_bos_mesaj(istemci: FlaskClient) -> None:
    detay_1 = istemci.get("/web/sahalar/1").get_data(as_text=True)
    assert "Emir Abacı" in detay_1
    assert "[Onaylı]" in detay_1

    istemci.delete("/rezervasyonlar/1")
    detay_1_iptal = istemci.get("/web/sahalar/1").get_data(as_text=True)
    assert "[İptal]" in detay_1_iptal

    detay_3 = istemci.get("/web/sahalar/3").get_data(as_text=True)
    assert "Bu saha için henüz rezervasyon yok." in detay_3
