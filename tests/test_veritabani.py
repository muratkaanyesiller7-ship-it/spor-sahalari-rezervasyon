"""SQLite kalıcı veritabanı katmanı için tmp_path tabanlı testler."""

from pathlib import Path

import pytest

from spor_rezervasyon.app import app_olustur
from spor_rezervasyon.rezervasyon import rezervasyon_olustur
from spor_rezervasyon.saha import saha_olustur
from spor_rezervasyon.veritabani import (
    SqliteDeposu,
    baslangic_verilerini_yukle,
    sqlite_depo_olustur,
)


def test_sqlite_baslangic_verisi_ve_tekrar_yukleme(tmp_path: Path) -> None:
    db_dosyasi = str(tmp_path / "test.db")
    depo = sqlite_depo_olustur(db_dosyasi, baslangic_verisi=True)

    assert len(depo.sahalari_listele()) == 3
    assert len(depo.rezervasyonlari_listele()) == 1

    baslangic_verilerini_yukle(db_dosyasi)
    assert len(depo.sahalari_listele()) == 3


def test_sqlite_bos_depo_ve_olmayan_kayitlar(tmp_path: Path) -> None:
    db_dosyasi = str(tmp_path / "bos.db")
    depo = sqlite_depo_olustur(db_dosyasi, baslangic_verisi=False)

    assert depo.sahalari_listele() == []
    assert depo.saha_getir(1) is None
    assert depo.rezervasyonlari_listele() == []
    assert depo.rezervasyon_getir(1) is None


def test_sqlite_kalicilik_ve_saha_filtreleme(tmp_path: Path) -> None:
    db_dosyasi = str(tmp_path / "kalici.db")
    ilk_depo = sqlite_depo_olustur(db_dosyasi, baslangic_verisi=False)

    yeni_saha = saha_olustur("Voleybol Sahası", "voleybol", 420.0, 9, 22, aktif=False)
    yeni_id = ilk_depo.saha_ekle(yeni_saha)

    ikinci_depo = SqliteDeposu(db_dosyasi)
    bulunan = ikinci_depo.saha_getir(yeni_id)
    assert bulunan is not None
    assert bulunan.ad == "Voleybol Sahası"
    assert bulunan.saatlik_ucret == pytest.approx(420.0)
    assert bulunan.aktif is False

    assert len(ikinci_depo.sahalari_listele(spor_turu=" VOLEYBOL ")) == 1
    assert ikinci_depo.sahalari_listele(spor_turu="tenis") == []


def test_sqlite_rezervasyon_ekle_getir_ve_filtrele(tmp_path: Path) -> None:
    db_dosyasi = str(tmp_path / "rez.db")
    depo = sqlite_depo_olustur(db_dosyasi, baslangic_verisi=True)
    saha = depo.saha_getir(2)
    assert saha is not None

    yeni_rez = rezervasyon_olustur(
        saha_id=2,
        saha=saha,
        musteri_adi="Emir Abacı",
        tarih="2026-12-22",
        baslangic_saati=14,
        bitis_saati=16,
    )
    rez_id = depo.rezervasyon_ekle(yeni_rez)

    ikinci_depo = SqliteDeposu(db_dosyasi)
    bulunan = ikinci_depo.rezervasyon_getir(rez_id)
    assert bulunan is not None
    assert bulunan.musteri_adi == "Emir Abacı"
    assert bulunan.toplam_ucret == pytest.approx(1300.0)

    saha_2 = ikinci_depo.rezervasyonlari_listele(saha_id=2)
    assert len(saha_2) == 1
    tarih_filtre = ikinci_depo.rezervasyonlari_listele(tarih=" 2026-12-22 ")
    assert len(tarih_filtre) == 1
    ikili = ikinci_depo.rezervasyonlari_listele(saha_id=2, tarih="2026-12-22")
    assert len(ikili) == 1
    assert ikinci_depo.rezervasyonlari_listele(saha_id=1, tarih="2026-12-22") == []


def test_sqlite_guncelle_ve_sil_islemleri(tmp_path: Path) -> None:
    db_dosyasi = str(tmp_path / "crud.db")
    depo = sqlite_depo_olustur(db_dosyasi, baslangic_verisi=True)

    guncel_saha = saha_olustur("Yeni Halı Saha", "futbol", 900.0, 9, 23)
    assert depo.saha_guncelle(1, guncel_saha) is True
    assert depo.saha_guncelle(999, guncel_saha) is False
    okunan_saha = depo.saha_getir(1)
    assert okunan_saha is not None
    assert okunan_saha.ad == "Yeni Halı Saha"

    guncel_rez = rezervasyon_olustur(1, guncel_saha, "Ali Veli", "2026-12-23", 10, 12)
    assert depo.rezervasyon_guncelle(1, guncel_rez) is True
    assert depo.rezervasyon_guncelle(999, guncel_rez) is False
    okunan_rez = depo.rezervasyon_getir(1)
    assert okunan_rez is not None
    assert okunan_rez.musteri_adi == "Ali Veli"

    assert depo.rezervasyon_sil(1) is True
    assert depo.rezervasyon_sil(1) is False
    assert depo.saha_sil(1) is True
    assert depo.saha_sil(1) is False


def test_flask_uygulamasi_sqlite_ile_kalici_calisir(tmp_path: Path) -> None:
    db_dosyasi = str(tmp_path / "app.db")
    ilk_uygulama = app_olustur(baslangic_verisi=True, db_yolu=db_dosyasi)
    assert ilk_uygulama.config["VERITABANI"] == db_dosyasi
    ilk_istemci = ilk_uygulama.test_client()

    post_yanit = ilk_istemci.post(
        "/rezervasyonlar",
        json={
            "saha_id": 2,
            "musteri_adi": "Kerem Yılmaz",
            "tarih": "2026-12-24",
            "baslangic_saati": 15,
            "bitis_saati": 17,
        },
    )
    assert post_yanit.status_code == 201
    rez_id = post_yanit.get_json()["id"]

    yeni_istemci = app_olustur(baslangic_verisi=True, db_yolu=db_dosyasi).test_client()
    okunan = yeni_istemci.get(f"/rezervasyonlar/{rez_id}")
    assert okunan.status_code == 200
    assert okunan.get_json()["musteri_adi"] == "Kerem Yılmaz"
