"""/rezervasyonlar Flask API uç noktaları için test_client testleri."""

import pytest
from flask.testing import FlaskClient

from spor_rezervasyon.app import app_olustur


@pytest.fixture
def istemci() -> FlaskClient:
    """Her test için başlangıç verili izole bir Flask test istemcisi üretir."""
    return app_olustur(baslangic_verisi=True).test_client()


def test_rezervasyonlar_baslangic_listesi(istemci: FlaskClient) -> None:
    yanit = istemci.get("/rezervasyonlar")
    assert yanit.status_code == 200
    liste = yanit.get_json()
    assert len(liste) == 1
    assert liste[0]["id"] == 1
    assert liste[0]["musteri_adi"] == "Emir Abacı"
    assert liste[0]["toplam_ucret"] == pytest.approx(1600.0)


def test_bos_depo_ile_rezervasyonlar_bos_doner() -> None:
    bos_istemci = app_olustur(baslangic_verisi=False).test_client()
    yanit = bos_istemci.get("/rezervasyonlar")
    assert yanit.status_code == 200
    assert yanit.get_json() == []


def test_rezervasyonlar_saha_ve_tarih_filtresi(istemci: FlaskClient) -> None:
    istemci.post(
        "/rezervasyonlar",
        json={
            "saha_id": 2,
            "musteri_adi": "Zeynep Demir",
            "tarih": "2026-12-21",
            "baslangic_saati": 14,
            "bitis_saati": 16,
        },
    )

    saha_2 = istemci.get("/rezervasyonlar?saha_id=2")
    assert saha_2.status_code == 200
    assert len(saha_2.get_json()) == 1
    assert saha_2.get_json()[0]["musteri_adi"] == "Zeynep Demir"

    tarih_filtre = istemci.get("/rezervasyonlar?tarih=2026-12-20")
    assert tarih_filtre.status_code == 200
    assert len(tarih_filtre.get_json()) == 1

    eslesmeyen = istemci.get("/rezervasyonlar?saha_id=1&tarih=2026-12-25")
    assert eslesmeyen.status_code == 200
    assert eslesmeyen.get_json() == []


def test_rezervasyonlar_gecersiz_saha_id_sorgusu_400_doner(
    istemci: FlaskClient,
) -> None:
    yanit = istemci.get("/rezervasyonlar?saha_id=abc")
    assert yanit.status_code == 400
    assert "tam sayı" in yanit.get_json()["hata"]


def test_tek_rezervasyon_getir_ve_404(istemci: FlaskClient) -> None:
    bulunan = istemci.get("/rezervasyonlar/1")
    assert bulunan.status_code == 200
    assert bulunan.get_json()["tarih"] == "2026-12-20"

    olmayan = istemci.get("/rezervasyonlar/999")
    assert olmayan.status_code == 404
    assert olmayan.get_json() == {"hata": "Rezervasyon bulunamadı."}


def test_yeni_rezervasyon_ekle_ve_tekrar_oku(istemci: FlaskClient) -> None:
    post_yanit = istemci.post(
        "/rezervasyonlar",
        json={
            "saha_id": 1,
            "musteri_adi": "  Mehmet Emir  ",
            "tarih": "2026-12-20",
            "baslangic_saati": 20,
            "bitis_saati": 22,
        },
    )
    assert post_yanit.status_code == 201
    eklenen = post_yanit.get_json()
    assert eklenen["id"] == 2
    assert eklenen["musteri_adi"] == "Mehmet Emir"
    assert eklenen["toplam_ucret"] == pytest.approx(1600.0)
    assert eklenen["durum"] == "onayli"

    get_yanit = istemci.get(f"/rezervasyonlar/{eklenen['id']}")
    assert get_yanit.status_code == 200
    assert get_yanit.get_json() == eklenen


def test_cakisan_rezervasyon_409_doner(istemci: FlaskClient) -> None:
    yanit = istemci.post(
        "/rezervasyonlar",
        json={
            "saha_id": 1,
            "musteri_adi": "Ayşe Kaya",
            "tarih": "2026-12-20",
            "baslangic_saati": 19,
            "bitis_saati": 21,
        },
    )
    assert yanit.status_code == 409
    assert "başka bir rezervasyon var" in yanit.get_json()["hata"]


def test_olmayan_sahaya_rezervasyon_404_doner(istemci: FlaskClient) -> None:
    yanit = istemci.post(
        "/rezervasyonlar",
        json={
            "saha_id": 99,
            "musteri_adi": "Can",
            "tarih": "2026-12-20",
            "baslangic_saati": 10,
            "bitis_saati": 12,
        },
    )
    assert yanit.status_code == 404
    assert "saha bulunamadı" in yanit.get_json()["hata"]


def test_pasif_sahaya_rezervasyon_400_doner(istemci: FlaskClient) -> None:
    saha_yanit = istemci.post(
        "/sahalar",
        json={
            "ad": "Bakımdaki Kort",
            "spor_turu": "tenis",
            "saatlik_ucret": 300,
            "aktif": False,
        },
    )
    pasif_id = saha_yanit.get_json()["id"]

    rez_yanit = istemci.post(
        "/rezervasyonlar",
        json={
            "saha_id": pasif_id,
            "musteri_adi": "Caner",
            "tarih": "2026-12-20",
            "baslangic_saati": 10,
            "bitis_saati": 12,
        },
    )
    assert rez_yanit.status_code == 400
    assert "Pasif" in rez_yanit.get_json()["hata"]


def test_gecersiz_json_govde_400_doner(istemci: FlaskClient) -> None:
    yanit = istemci.post("/rezervasyonlar", data="metin", content_type="text/plain")
    assert yanit.status_code == 400
    assert "JSON" in yanit.get_json()["hata"]


def test_json_liste_govde_rezervasyon_400_doner(istemci: FlaskClient) -> None:
    yanit = istemci.post("/rezervasyonlar", json=["gecersiz"])
    assert yanit.status_code == 400
    assert "JSON" in yanit.get_json()["hata"]


def test_rezervasyonlar_bosluklu_tarih_sorgusu_temizlenir(
    istemci: FlaskClient,
) -> None:
    yanit = istemci.get("/rezervasyonlar?tarih=%202026-12-20%20")
    assert yanit.status_code == 200
    assert len(yanit.get_json()) == 1


def test_rezervasyonlar_musteri_filtresi(istemci: FlaskClient) -> None:
    eslesen = istemci.get("/rezervasyonlar?musteri=%20emir%20")
    assert eslesen.status_code == 200
    assert len(eslesen.get_json()) == 1
    assert eslesen.get_json()[0]["musteri_adi"] == "Emir Abacı"

    bulunamayan = istemci.get("/rezervasyonlar?musteri=OlmayanKisi")
    assert bulunamayan.status_code == 200
    assert bulunamayan.get_json() == []


@pytest.mark.parametrize("sorgu", ["saha_id=0", "saha_id=-3"])
def test_rezervasyonlar_pozitif_olmayan_saha_id_400_doner(
    istemci: FlaskClient,
    sorgu: str,
) -> None:
    yanit = istemci.get(f"/rezervasyonlar?{sorgu}")
    assert yanit.status_code == 400
    assert "pozitif" in yanit.get_json()["hata"]


@pytest.mark.parametrize("tarih", ["2026-02-30", "20-12-2026", "gecersiz"])
def test_rezervasyonlar_gecersiz_tarih_sorgusu_400_doner(
    istemci: FlaskClient,
    tarih: str,
) -> None:
    yanit = istemci.get(f"/rezervasyonlar?tarih={tarih}")
    assert yanit.status_code == 400
    assert "hata" in yanit.get_json()


def test_tanimsiz_yol_ve_desteklenmeyen_metot_json_hata_doner(
    istemci: FlaskClient,
) -> None:
    bulunamadi = istemci.get("/olmayan-uc-nokta")
    assert bulunamadi.status_code == 404
    assert bulunamadi.get_json() == {"hata": "İstenen adres bulunamadı."}

    metot_yasak = istemci.delete("/sahalar")
    assert metot_yasak.status_code == 405
    assert metot_yasak.get_json() == {
        "hata": "Bu adres için HTTP metodu desteklenmiyor."
    }


@pytest.mark.parametrize(
    "govde",
    [
        {
            "musteri_adi": "Ali",
            "tarih": "2026-12-20",
            "baslangic_saati": 10,
            "bitis_saati": 12,
        },
        {
            "saha_id": True,
            "musteri_adi": "Ali",
            "tarih": "2026-12-20",
            "baslangic_saati": 10,
            "bitis_saati": 12,
        },
        {
            "saha_id": 1,
            "musteri_adi": 123,
            "tarih": "2026-12-20",
            "baslangic_saati": 10,
            "bitis_saati": 12,
        },
        {
            "saha_id": 1,
            "musteri_adi": "Ali",
            "tarih": "20-12-2026",
            "baslangic_saati": 10,
            "bitis_saati": 12,
        },
        {
            "saha_id": 1,
            "musteri_adi": "Ali",
            "tarih": "2026-12-20",
            "baslangic_saati": "10",
            "bitis_saati": 12,
        },
        {
            "saha_id": 1,
            "musteri_adi": "Ali",
            "tarih": "2026-12-20",
            "baslangic_saati": 10,
            "bitis_saati": 16,
        },
    ],
)
def test_rezervasyon_ekle_gecersiz_veri_400_doner(
    istemci: FlaskClient,
    govde: dict[str, object],
) -> None:
    yanit = istemci.post("/rezervasyonlar", json=govde)
    assert yanit.status_code == 400
    assert "hata" in yanit.get_json()


def test_rezervasyon_guncelle_put_basarili_ve_hatalar(istemci: FlaskClient) -> None:
    ikinci = istemci.post(
        "/rezervasyonlar",
        json={
            "saha_id": 1,
            "musteri_adi": "Ali Can",
            "tarih": "2026-12-20",
            "baslangic_saati": 14,
            "bitis_saati": 16,
        },
    )
    assert ikinci.status_code == 201

    guncel = istemci.put(
        "/rezervasyonlar/1",
        json={
            "saha_id": 1,
            "musteri_adi": "Emir Abacı",
            "tarih": "2026-12-20",
            "baslangic_saati": 19,
            "bitis_saati": 22,
        },
    )
    assert guncel.status_code == 200
    assert guncel.get_json()["toplam_ucret"] == pytest.approx(2400.0)

    olmayan = istemci.put(
        "/rezervasyonlar/999",
        json={
            "saha_id": 1,
            "musteri_adi": "Ali",
            "tarih": "2026-12-20",
            "baslangic_saati": 10,
            "bitis_saati": 12,
        },
    )
    assert olmayan.status_code == 404

    cakisan = istemci.put(
        "/rezervasyonlar/1",
        json={
            "saha_id": 1,
            "musteri_adi": "Emir Abacı",
            "tarih": "2026-12-20",
            "baslangic_saati": 14,
            "bitis_saati": 16,
        },
    )
    assert cakisan.status_code == 409


def test_rezervasyon_iptal_delete_saati_bosaltir(istemci: FlaskClient) -> None:
    iptal = istemci.delete("/rezervasyonlar/1")
    assert iptal.status_code == 200
    assert iptal.get_json() == {"iptal_edildi": 1, "durum": "iptal"}

    olmayan = istemci.delete("/rezervasyonlar/999")
    assert olmayan.status_code == 404

    yeni = istemci.post(
        "/rezervasyonlar",
        json={
            "saha_id": 1,
            "musteri_adi": "Yeni Müşteri",
            "tarih": "2026-12-20",
            "baslangic_saati": 18,
            "bitis_saati": 20,
        },
    )
    assert yeni.status_code == 201


def test_rezervasyon_guncelle_put_hatali_istekler_400_doner(
    istemci: FlaskClient,
) -> None:
    bozuk = istemci.put("/rezervasyonlar/1", data="metin", content_type="text/plain")
    assert bozuk.status_code == 400

    hatali = istemci.put(
        "/rezervasyonlar/1",
        json={
            "saha_id": 1,
            "musteri_adi": "A",
            "tarih": "2026-12-20",
            "baslangic_saati": 10,
            "bitis_saati": 12,
        },
    )
    assert hatali.status_code == 400
    assert "Müşteri adı" in hatali.get_json()["hata"]
