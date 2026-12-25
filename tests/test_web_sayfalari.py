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


def test_web_sayfalar_ortak_iskeleti_kullanir(istemci: FlaskClient) -> None:
    for adres in ["/web", "/web/sahalar/2", "/web/sahalar/yeni"]:
        html = istemci.get(adres).get_data(as_text=True)
        assert "Saha ekle</a>" in html
        assert "/static/stil.css" in html


def test_web_saha_formu_acilir(istemci: FlaskClient) -> None:
    yanit = istemci.get("/web/sahalar/yeni")
    assert yanit.status_code == 200
    html = yanit.get_data(as_text=True)
    assert '<input name="ad"' in html
    assert '<input name="spor_turu"' in html


def test_web_formla_saha_ekle_ve_yonlendir(istemci: FlaskClient) -> None:
    form = {
        "ad": "Üniversite Kortu",
        "spor_turu": "tenis",
        "saatlik_ucret": "480",
        "acilis_saati": "8",
        "kapanis_saati": "22",
    }
    yanit = istemci.post("/web/sahalar/yeni", data=form)
    assert yanit.status_code == 302
    assert "/web/sahalar/" in yanit.headers["Location"]

    detay = istemci.post("/web/sahalar/yeni", data=form, follow_redirects=True)
    assert detay.status_code == 200
    assert "<h1>Üniversite Kortu</h1>" in detay.get_data(as_text=True)


@pytest.mark.parametrize(
    ("form", "beklenen_hata"),
    [
        (
            {"ad": "", "spor_turu": "futbol", "saatlik_ucret": "500"},
            "3 ile 60 karakter",
        ),
        (
            {"ad": "Yeni Saha", "spor_turu": "futbol", "saatlik_ucret": "abc"},
            "Saatlik ücret geçerli bir sayı olmalıdır.",
        ),
        (
            {
                "ad": "Yeni Saha",
                "spor_turu": "futbol",
                "saatlik_ucret": "500",
                "acilis_saati": "sekiz",
            },
            "Açılış saati tam sayı olmalıdır.",
        ),
    ],
)
def test_web_hatali_form_400_ve_girdiyi_korur(
    istemci: FlaskClient,
    form: dict[str, str],
    beklenen_hata: str,
) -> None:
    yanit = istemci.post("/web/sahalar/yeni", data=form)
    assert yanit.status_code == 400
    html = yanit.get_data(as_text=True)
    assert beklenen_hata in html
    assert 'value="futbol"' in html


def test_web_saha_sil_dugmesi_ve_404(istemci: FlaskClient) -> None:
    yanit = istemci.post(
        "/web/sahalar/yeni",
        data={"ad": "Silinecek Kort", "spor_turu": "tenis", "saatlik_ucret": "400"},
    )
    detay_yolu = yanit.headers["Location"]
    assert "/sil" in istemci.get(detay_yolu).get_data(as_text=True)

    sil_yanit = istemci.post(detay_yolu + "/sil")
    assert sil_yanit.status_code == 302
    assert sil_yanit.headers["Location"].endswith("/web")
    assert istemci.get(detay_yolu).status_code == 404

    olmayan_sil = istemci.post("/web/sahalar/9999/sil")
    assert olmayan_sil.status_code == 404
    assert "Saha bulunamadı" in olmayan_sil.get_data(as_text=True)
