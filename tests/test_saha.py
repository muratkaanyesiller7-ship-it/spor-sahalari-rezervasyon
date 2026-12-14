"""Saha veri modeli ve doğrulama kuralları için birim testleri."""

import math

import pytest

from spor_rezervasyon.saha import (
    calisma_saatlerini_dogrula,
    saatlik_ucreti_dogrula,
    saha_adini_dogrula,
    saha_olustur,
    saha_sozluge_cevir,
    spor_turunu_dogrula,
)


def test_gecerli_saha_olusturma():
    saha = saha_olustur(
        ad="  Merkez Halı Saha  ",
        spor_turu="FUTBOL",
        saatlik_ucret=850.0,
        acilis_saati=9,
        kapanis_saati=23,
    )
    assert saha.ad == "Merkez Halı Saha"
    assert saha.spor_turu == "futbol"
    assert saha.saatlik_ucret == pytest.approx(850.0)
    assert saha.acilis_saati == 9
    assert saha.kapanis_saati == 23
    assert saha.aktif is True


@pytest.mark.parametrize("ad", ["abc", "A" * 60])
def test_saha_adi_sinir_degerleri_gecerli(ad):
    assert saha_adini_dogrula(ad) == ad


@pytest.mark.parametrize("ad", ["", "   ", "ab", "A" * 61])
def test_saha_adi_gecersiz_hata_verir(ad):
    with pytest.raises(ValueError, match="3 ile 60"):
        saha_adini_dogrula(ad)


@pytest.mark.parametrize("tur", ["futbol", " Basketbol ", "TENIS", "voleybol"])
def test_spor_turu_gecerli(tur):
    assert spor_turunu_dogrula(tur) == tur.strip().lower()


@pytest.mark.parametrize("tur", ["", "yuzme", "golf"])
def test_spor_turu_gecersiz_hata_verir(tur):
    with pytest.raises(ValueError, match="Geçersiz spor türü"):
        spor_turunu_dogrula(tur)


def test_saatlik_ucret_sinir_ve_approx():
    assert saatlik_ucreti_dogrula(50.0) == pytest.approx(50.0)
    assert saatlik_ucreti_dogrula(5000.0) == pytest.approx(5000.0)
    assert saatlik_ucreti_dogrula(150.10 + 0.20) == pytest.approx(150.30)


@pytest.mark.parametrize("ucret", [49.99, 5000.01, -10.0, math.nan, math.inf, True])
def test_saatlik_ucret_gecersiz_hata_verir(ucret):
    with pytest.raises(ValueError):
        saatlik_ucreti_dogrula(ucret)


def test_calisma_saatleri_sinir_degerleri():
    assert calisma_saatlerini_dogrula(6, 24) == (6, 24)
    assert calisma_saatlerini_dogrula(8, 9) == (8, 9)


@pytest.mark.parametrize(
    ("acilis", "kapanis"),
    [
        (5, 23),
        (8, 25),
        (10, 10),
        (18, 12),
        (True, 20),
        (8, False),
    ],
)
def test_calisma_saatleri_gecersiz_hata_verir(acilis, kapanis):
    with pytest.raises(ValueError):
        calisma_saatlerini_dogrula(acilis, kapanis)


def test_saha_sozluge_cevir_id_ile_ve_idsiz():
    saha = saha_olustur("Tenis Kortu 1", "tenis", 400.0)

    idsiz = saha_sozluge_cevir(saha)
    assert "id" not in idsiz
    assert idsiz["ad"] == "Tenis Kortu 1"

    idli = saha_sozluge_cevir(saha, saha_id=7)
    assert idli["id"] == 7
    assert idli["spor_turu"] == "tenis"
