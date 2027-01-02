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


def test_bellek_ve_sqlite_guncelleme_silme_iptal(tmp_path: object) -> None:
    from pathlib import Path

    from spor_rezervasyon.depo import depo_olustur
    from spor_rezervasyon.rezervasyon import Rezervasyon
    from spor_rezervasyon.saha import Saha
    from spor_rezervasyon.veritabani import SqliteDeposu, sqlite_depo_olustur

    assert isinstance(tmp_path, Path)
    bellek = depo_olustur(baslangic_verisi=True)
    assert bellek.rezervasyonlar[1].musteri_adi == "Emir Abacı"

    yeni_saha = Saha(ad="Yeni Merkez", spor_turu="futbol", saatlik_ucret=900.0)
    assert bellek.saha_guncelle(1, yeni_saha) is True
    assert bellek.sahalar[1].ad == "Yeni Merkez"
    assert bellek.saha_guncelle(999, yeni_saha) is False

    yeni_rez = Rezervasyon(
        saha_id=1,
        musteri_adi="Emir Abacı",
        tarih="2026-12-20",
        baslangic_saati=19,
        bitis_saati=21,
        toplam_ucret=1800.0,
    )
    assert bellek.rezervasyon_guncelle(1, yeni_rez) is True
    assert bellek.rezervasyonlar[1].bitis_saati == 21
    assert bellek.rezervasyon_guncelle(999, yeni_rez) is False
    assert bellek.rezervasyon_iptal(1) is True
    assert bellek.rezervasyonlar[1].durum == "iptal"
    assert bellek.rezervasyon_iptal(999) is False
    assert bellek.saha_sil(3) is True
    assert bellek.saha_sil(999) is False

    db_yolu = str(tmp_path / "crud.db")
    sqlite_depo = sqlite_depo_olustur(db_yolu, baslangic_verisi=True)
    assert sqlite_depo.saha_guncelle(1, yeni_saha) is True
    assert sqlite_depo.saha_guncelle(999, yeni_saha) is False
    saha_1 = sqlite_depo.saha_getir(1)
    assert saha_1 is not None
    assert saha_1.ad == "Yeni Merkez"

    assert sqlite_depo.rezervasyon_guncelle(1, yeni_rez) is True
    assert sqlite_depo.rezervasyon_guncelle(999, yeni_rez) is False
    rez_1 = sqlite_depo.rezervasyon_getir(1)
    assert rez_1 is not None
    assert rez_1.toplam_ucret == pytest.approx(1800.0)

    assert sqlite_depo.rezervasyon_iptal(1) is True
    assert sqlite_depo.rezervasyon_iptal(999) is False
    iptal_rez = sqlite_depo.rezervasyon_getir(1)
    assert iptal_rez is not None
    assert iptal_rez.durum == "iptal"

    assert sqlite_depo.saha_sil(3) is True
    assert sqlite_depo.saha_sil(999) is False
    assert SqliteDeposu(db_yolu).saha_getir(3) is None


def test_flask_uygulamasi_sqlite_ile_kalici_calisir(tmp_path: object) -> None:
    from pathlib import Path

    from spor_rezervasyon.app import app_olustur

    assert isinstance(tmp_path, Path)
    db_yolu = str(tmp_path / "canli.db")
    istemci_1 = app_olustur(
        baslangic_verisi=True, veritabani_yolu=db_yolu
    ).test_client()

    yeni_saha = istemci_1.post(
        "/sahalar",
        json={"ad": "Kalıcı Kort", "spor_turu": "tenis", "saatlik_ucret": 450},
    )
    assert yeni_saha.status_code == 201
    saha_id = yeni_saha.get_json()["id"]

    guncel = istemci_1.put(
        f"/sahalar/{saha_id}",
        json={"ad": "Kalıcı Tenis", "spor_turu": "tenis", "saatlik_ucret": 500},
    )
    assert guncel.status_code == 200
    assert istemci_1.delete("/sahalar/3").status_code == 200

    yeni_rez = istemci_1.post(
        "/rezervasyonlar",
        json={
            "saha_id": saha_id,
            "musteri_adi": "Murat Yeşiller",
            "tarih": "2027-01-05",
            "baslangic_saati": 10,
            "bitis_saati": 12,
        },
    )
    assert yeni_rez.status_code == 201

    istemci_2 = app_olustur(
        baslangic_verisi=True, veritabani_yolu=db_yolu
    ).test_client()
    sahalar = istemci_2.get("/sahalar").get_json()
    assert [s["ad"] for s in sahalar] == [
        "Merkez Halı Saha",
        "Olimpik Basketbol Salonu",
        "Kalıcı Tenis",
    ]
    rezler = istemci_2.get("/rezervasyonlar").get_json()
    assert any(r["musteri_adi"] == "Murat Yeşiller" for r in rezler)


def test_kok_app_modulu_sqlite_kullanir(
    tmp_path: object,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import importlib
    from pathlib import Path

    assert isinstance(tmp_path, Path)
    db_yolu = tmp_path / "gunicorn.db"
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("SPOR_DB_YOLU", str(db_yolu))
    kok_app = importlib.import_module("app")
    kok_app = importlib.reload(kok_app)

    yanit = kok_app.app.test_client().get("/sahalar")
    assert yanit.status_code == 200
    assert db_yolu.exists()


def test_iptal_rezervasyonlu_saha_sqlite_ve_bellekte_silinir(tmp_path: Path) -> None:
    from spor_rezervasyon.app import app_olustur
    from spor_rezervasyon.depo import depo_olustur

    bellek = depo_olustur(baslangic_verisi=True)
    saha_2 = bellek.saha_getir(2)
    assert saha_2 is not None
    bellek.rezervasyon_ekle(
        rezervasyon_olustur(2, saha_2, "Korunan Müşteri", "2027-01-06", 10, 12)
    )
    assert bellek.rezervasyon_iptal(1) is True
    assert bellek.saha_sil(1) is True
    assert len(bellek.rezervasyonlari_listele(saha_id=2)) == 1

    db_yolu = str(tmp_path / "fk_sil.db")
    istemci = app_olustur(baslangic_verisi=True, veritabani_yolu=db_yolu).test_client()
    assert istemci.delete("/rezervasyonlar/1").status_code == 200
    silme = istemci.delete("/sahalar/1")
    assert silme.status_code == 200
    assert istemci.get("/sahalar/1").status_code == 404
