"""SQLite kalıcı veritabanı katmanı için tmp_path tabanlı testler."""

from pathlib import Path

import pytest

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
