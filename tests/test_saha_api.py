"""/sahalar Flask API uç noktaları için test_client testleri."""

import pytest
from flask.testing import FlaskClient

from spor_rezervasyon.app import app_olustur
from spor_rezervasyon.depo import depo_olustur
from spor_rezervasyon.saha import saha_olustur


@pytest.fixture
def istemci() -> FlaskClient:
    """Her test için başlangıç verili izole bir Flask test istemcisi üretir."""
    uygulama = app_olustur(baslangic_verisi=True)
    return uygulama.test_client()


def test_ana_sayfa_durum_bilgisi(istemci: FlaskClient) -> None:
    yanit = istemci.get("/")
    assert yanit.status_code == 200
    veri = yanit.get_json()
    assert veri["durum"] == "calisiyor"


def test_sahalar_listesi_baslangic_kayitlari(istemci: FlaskClient) -> None:
    yanit = istemci.get("/sahalar")
    assert yanit.status_code == 200
    sahalar = yanit.get_json()
    assert len(sahalar) == 3
    assert sahalar[0]["ad"] == "Merkez Halı Saha"
    assert sahalar[0]["id"] == 1


def test_bos_depo_ile_sahalar_bos_liste_doner() -> None:
    bos_istemci = app_olustur(baslangic_verisi=False).test_client()
    yanit = bos_istemci.get("/sahalar")
    assert yanit.status_code == 200
    assert yanit.get_json() == []


@pytest.mark.parametrize(
    ("sorgu", "beklenen_adet"),
    [
        ("futbol", 1),
        (" TENIS ", 1),
        ("voleybol", 0),
    ],
)
def test_sahalar_spor_turu_filtresi(
    istemci: FlaskClient,
    sorgu: str,
    beklenen_adet: int,
) -> None:
    yanit = istemci.get(f"/sahalar?spor_turu={sorgu}")
    assert yanit.status_code == 200
    assert len(yanit.get_json()) == beklenen_adet


def test_sahalar_aktif_filtresi_ve_gecersiz_400(istemci: FlaskClient) -> None:
    istemci.post(
        "/sahalar",
        json={
            "ad": "Bakımdaki Saha",
            "spor_turu": "tenis",
            "saatlik_ucret": 350.0,
            "aktif": False,
        },
    )

    aktifler = istemci.get("/sahalar?aktif=true")
    assert aktifler.status_code == 200
    assert len(aktifler.get_json()) == 3

    pasifler = istemci.get("/sahalar?aktif=FALSE")
    assert pasifler.status_code == 200
    assert len(pasifler.get_json()) == 1
    assert pasifler.get_json()[0]["ad"] == "Bakımdaki Saha"

    hatali = istemci.get("/sahalar?aktif=belki")
    assert hatali.status_code == 400
    assert "true veya false" in hatali.get_json()["hata"]


def test_tek_saha_getir_basarili(istemci: FlaskClient) -> None:
    yanit = istemci.get("/sahalar/2")
    assert yanit.status_code == 200
    veri = yanit.get_json()
    assert veri["id"] == 2
    assert veri["ad"] == "Olimpik Basketbol Salonu"
    assert veri["spor_turu"] == "basketbol"


def test_olmayan_saha_404_doner(istemci: FlaskClient) -> None:
    yanit = istemci.get("/sahalar/999")
    assert yanit.status_code == 404
    assert yanit.get_json() == {"hata": "Saha bulunamadı."}


def test_yeni_saha_ekle_ve_tekrar_oku(istemci: FlaskClient) -> None:
    gonderilen = {
        "ad": "  Kapalı Voleybol Salonu  ",
        "spor_turu": "VOLEYBOL",
        "saatlik_ucret": 550.5,
        "acilis_saati": 9,
        "kapanis_saati": 22,
        "aktif": True,
    }
    post_yanit = istemci.post("/sahalar", json=gonderilen)
    assert post_yanit.status_code == 201
    eklenen = post_yanit.get_json()
    assert eklenen["id"] == 4
    assert eklenen["ad"] == "Kapalı Voleybol Salonu"
    assert eklenen["spor_turu"] == "voleybol"
    assert eklenen["saatlik_ucret"] == pytest.approx(550.5)

    get_yanit = istemci.get(f"/sahalar/{eklenen['id']}")
    assert get_yanit.status_code == 200
    assert get_yanit.get_json() == eklenen


def test_yeni_saha_varsayilan_alanlarla_eklenir(istemci: FlaskClient) -> None:
    post_yanit = istemci.post(
        "/sahalar",
        json={"ad": "Semt Sahası", "spor_turu": "futbol", "saatlik_ucret": 400},
    )
    assert post_yanit.status_code == 201
    eklenen = post_yanit.get_json()
    assert eklenen["acilis_saati"] == 8
    assert eklenen["kapanis_saati"] == 23
    assert eklenen["aktif"] is True


def test_gecersiz_json_govde_400_doner(istemci: FlaskClient) -> None:
    yanit = istemci.post("/sahalar", data="duz metin", content_type="text/plain")
    assert yanit.status_code == 400
    assert "JSON" in yanit.get_json()["hata"]


def test_json_liste_govde_400_doner(istemci: FlaskClient) -> None:
    yanit = istemci.post("/sahalar", json=[1, 2, 3])
    assert yanit.status_code == 400
    assert "JSON" in yanit.get_json()["hata"]


def test_pasif_saha_ekleme_ve_turkce_json_destegi(istemci: FlaskClient) -> None:
    yanit = istemci.post(
        "/sahalar",
        json={
            "ad": "Çim Saha Şube",
            "spor_turu": "futbol",
            "saatlik_ucret": 750.0,
            "aktif": False,
        },
    )
    assert yanit.status_code == 201
    ham_metin = yanit.get_data(as_text=True)
    assert "Çim Saha Şube" in ham_metin
    assert yanit.get_json()["aktif"] is False


@pytest.mark.parametrize(
    "govde",
    [
        {"spor_turu": "futbol", "saatlik_ucret": 500},
        {"ad": 123, "spor_turu": "futbol", "saatlik_ucret": 500},
        {"ad": "Saha 1", "spor_turu": "futbol", "saatlik_ucret": "besyuz"},
        {"ad": "Saha 1", "spor_turu": "futbol", "saatlik_ucret": True},
        {
            "ad": "Saha 1",
            "spor_turu": "futbol",
            "saatlik_ucret": 500,
            "acilis_saati": "8",
        },
        {"ad": "Saha 1", "spor_turu": "futbol", "saatlik_ucret": 500, "aktif": "evet"},
        {"ad": "ab", "spor_turu": "futbol", "saatlik_ucret": 500},
        {"ad": "Saha 1", "spor_turu": "yuzme", "saatlik_ucret": 500},
        {"ad": "Saha 1", "spor_turu": "futbol", "saatlik_ucret": 10},
        {
            "ad": "Saha 1",
            "spor_turu": "futbol",
            "saatlik_ucret": 500,
            "acilis_saati": 20,
            "kapanis_saati": 18,
        },
    ],
)
def test_saha_ekle_gecersiz_veri_400_doner(
    istemci: FlaskClient,
    govde: dict[str, object],
) -> None:
    yanit = istemci.post("/sahalar", json=govde)
    assert yanit.status_code == 400
    assert "hata" in yanit.get_json()


def test_saha_guncelle_basarili_ve_tekrar_okunur(istemci: FlaskClient) -> None:
    post_yanit = istemci.post(
        "/sahalar",
        json={"ad": "Eski Saha", "spor_turu": "futbol", "saatlik_ucret": 500},
    )
    saha_id = post_yanit.get_json()["id"]

    put_yanit = istemci.put(
        f"/sahalar/{saha_id}",
        json={
            "ad": "Yenilenmiş Saha",
            "spor_turu": "tenis",
            "saatlik_ucret": 620.0,
            "acilis_saati": 7,
            "kapanis_saati": 22,
            "aktif": False,
        },
    )
    assert put_yanit.status_code == 200
    guncel = put_yanit.get_json()
    assert guncel["ad"] == "Yenilenmiş Saha"
    assert guncel["spor_turu"] == "tenis"
    assert guncel["aktif"] is False

    okunan = istemci.get(f"/sahalar/{saha_id}").get_json()
    assert okunan == guncel


def test_saha_guncelle_hatali_veri_400_kaydi_bozmaz(istemci: FlaskClient) -> None:
    post_yanit = istemci.post(
        "/sahalar",
        json={"ad": "Korunan Saha", "spor_turu": "futbol", "saatlik_ucret": 500},
    )
    saha_id = post_yanit.get_json()["id"]

    gecersiz_json = istemci.put(
        f"/sahalar/{saha_id}", data="bozuk", content_type="text/plain"
    )
    assert gecersiz_json.status_code == 400

    gecersiz_veri = istemci.put(
        f"/sahalar/{saha_id}",
        json={"ad": "ab", "spor_turu": "futbol", "saatlik_ucret": 500},
    )
    assert gecersiz_veri.status_code == 400
    assert istemci.get(f"/sahalar/{saha_id}").get_json()["ad"] == "Korunan Saha"


def test_olmayan_saha_guncelleme_404_doner(istemci: FlaskClient) -> None:
    yanit = istemci.put(
        "/sahalar/9999",
        json={"ad": "Olmayan Saha", "spor_turu": "futbol", "saatlik_ucret": 500},
    )
    assert yanit.status_code == 404
    assert yanit.get_json() == {"hata": "Saha bulunamadı."}
    depo = depo_olustur(baslangic_verisi=False)
    assert depo.saha_guncelle(9999, saha_olustur("Test Saha", "futbol", 500.0)) is False


def test_saha_sil_basarili_ve_404_doner(istemci: FlaskClient) -> None:
    post_yanit = istemci.post(
        "/sahalar",
        json={"ad": "Silinecek Saha", "spor_turu": "voleybol", "saatlik_ucret": 400},
    )
    saha_id = post_yanit.get_json()["id"]

    sil_yanit = istemci.delete(f"/sahalar/{saha_id}")
    assert sil_yanit.status_code == 200
    assert sil_yanit.get_json() == {"mesaj": "Saha silindi."}
    assert istemci.get(f"/sahalar/{saha_id}").status_code == 404

    tekrar_sil = istemci.delete(f"/sahalar/{saha_id}")
    assert tekrar_sil.status_code == 404
    assert tekrar_sil.get_json() == {"hata": "Saha bulunamadı."}
