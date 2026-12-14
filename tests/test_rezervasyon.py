"""Rezervasyon kuralları için parametrize ve hypothesis tabanlı testler."""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from spor_rezervasyon.rezervasyon import (
    musteri_adini_dogrula,
    rezervasyon_olustur,
    rezervasyon_saatlerini_dogrula,
    rezervasyon_sozluge_cevir,
    saatler_cakisiyor_mu,
    tarihi_dogrula,
    ucret_hesapla,
)
from spor_rezervasyon.saha import saha_olustur


@pytest.mark.parametrize(
    ("a1", "a2", "b1", "b2", "beklenen"),
    [
        (10, 12, 10, 12, True),
        (10, 12, 11, 13, True),
        (11, 13, 10, 12, True),
        (10, 14, 11, 12, True),
        (10, 12, 12, 14, False),
        (12, 14, 10, 12, False),
        (8, 10, 15, 17, False),
    ],
)
def test_saat_cakismasi_senaryolari(a1, a2, b1, b2, beklenen):
    assert saatler_cakisiyor_mu(a1, a2, b1, b2) is beklenen


@given(
    a1=st.integers(min_value=6, max_value=22),
    sure_a=st.integers(min_value=1, max_value=4),
    b1=st.integers(min_value=6, max_value=22),
    sure_b=st.integers(min_value=1, max_value=4),
)
def test_saat_cakismasi_simetriktir(a1, sure_a, b1, sure_b):
    a2 = a1 + sure_a
    b2 = b1 + sure_b
    assert saatler_cakisiyor_mu(a1, a2, b1, b2) == saatler_cakisiyor_mu(b1, b2, a1, a2)


@pytest.mark.parametrize(
    ("saatlik", "baslangic", "bitis", "beklenen"),
    [
        (500.0, 10, 11, 500.0),
        (333.33, 14, 17, 999.99),
        (199.95, 18, 20, 399.90),
    ],
)
def test_ucret_hesaplama(saatlik, baslangic, bitis, beklenen):
    assert ucret_hesapla(saatlik, baslangic, bitis) == pytest.approx(beklenen)


@given(
    saatlik=st.floats(min_value=50.0, max_value=5000.0, allow_nan=False),
    baslangic=st.integers(min_value=6, max_value=20),
    sure=st.integers(min_value=1, max_value=4),
)
def test_ucret_pozitif_ve_sureyle_artar(saatlik, baslangic, sure):
    toplam = ucret_hesapla(saatlik, baslangic, baslangic + sure)
    assert toplam >= 50.0


def test_ucret_hesaplama_gecersiz_saat_hata_verir():
    with pytest.raises(ValueError, match="Bitiş saati"):
        ucret_hesapla(400.0, 15, 15)


@pytest.mark.parametrize("ad", ["  Ali  ", "A" * 60])
def test_musteri_adi_gecerli(ad):
    assert musteri_adini_dogrula(ad) == ad.strip()


@pytest.mark.parametrize("ad", ["", " ", "A", "A" * 61])
def test_musteri_adi_gecersiz_hata_verir(ad):
    with pytest.raises(ValueError, match="2 ile 60"):
        musteri_adini_dogrula(ad)


@pytest.mark.parametrize("tarih", ["2026-12-20", " 2026-02-28 "])
def test_tarih_gecerli(tarih):
    assert tarihi_dogrula(tarih) == tarih.strip()


@pytest.mark.parametrize("tarih", ["20261220", "20-12-2026", "2026-02-30", "gecersiz"])
def test_tarih_gecersiz_hata_verir(tarih):
    with pytest.raises(ValueError):
        tarihi_dogrula(tarih)


@pytest.mark.parametrize(
    ("baslangic", "bitis"),
    [
        (True, 12),
        (10, False),
        (7, 9),
        (20, 24),
        (12, 12),
        (10, 15),
    ],
)
def test_rezervasyon_saatleri_gecersiz_hata_verir(baslangic, bitis):
    with pytest.raises(ValueError):
        rezervasyon_saatlerini_dogrula(
            baslangic, bitis, acilis_saati=8, kapanis_saati=23
        )


def test_gecerli_rezervasyon_olusturma_ve_sozluk():
    saha = saha_olustur("Merkez Halı Saha", "futbol", 600.0, 8, 23)
    rez = rezervasyon_olustur(
        saha_id=1,
        saha=saha,
        musteri_adi=" Mehmet Emir ",
        tarih="2026-12-20",
        baslangic_saati=19,
        bitis_saati=21,
    )
    assert rez.musteri_adi == "Mehmet Emir"
    assert rez.toplam_ucret == pytest.approx(1200.0)
    assert rez.durum == "onayli"

    idsiz = rezervasyon_sozluge_cevir(rez)
    assert "id" not in idsiz
    idli = rezervasyon_sozluge_cevir(rez, rezervasyon_id=3)
    assert idli["id"] == 3


def test_pasif_sahaya_rezervasyon_hata_verir():
    pasif_saha = saha_olustur("Bakımdaki Kort", "tenis", 300.0, aktif=False)
    with pytest.raises(ValueError, match="Pasif"):
        rezervasyon_olustur(1, pasif_saha, "Ali Kaya", "2026-12-20", 10, 12)


def test_cakisan_rezervasyon_engellenir_iptal_olana_izin_verilir():
    saha = saha_olustur("Basketbol Salonu", "basketbol", 500.0)
    mevcut_onayli = rezervasyon_olustur(1, saha, "Ali", "2026-12-20", 14, 16)
    mevcut_iptal = rezervasyon_olustur(1, saha, "Veli", "2026-12-21", 14, 16)
    iptal_kayit = type(mevcut_iptal)(
        saha_id=mevcut_iptal.saha_id,
        musteri_adi=mevcut_iptal.musteri_adi,
        tarih=mevcut_iptal.tarih,
        baslangic_saati=mevcut_iptal.baslangic_saati,
        bitis_saati=mevcut_iptal.bitis_saati,
        toplam_ucret=mevcut_iptal.toplam_ucret,
        durum="iptal",
    )

    with pytest.raises(ValueError, match="başka bir rezervasyon var"):
        rezervasyon_olustur(
            1, saha, "Ayşe", "2026-12-20", 15, 17, mevcutlar=[mevcut_onayli]
        )

    yeni = rezervasyon_olustur(
        1, saha, "Ayşe", "2026-12-21", 14, 16, mevcutlar=[iptal_kayit]
    )
    assert yeni.durum == "onayli"
