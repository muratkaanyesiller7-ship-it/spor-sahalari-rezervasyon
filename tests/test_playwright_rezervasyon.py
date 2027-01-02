"""Rezervasyon web sayfaları için Playwright tarayıcı testleri."""

from collections.abc import Iterator
from pathlib import Path
from threading import Thread

import pytest
from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server

from spor_rezervasyon.app import app_olustur


@pytest.fixture
def canli_adres() -> Iterator[str]:
    """Test süresince Flask uygulamasını yerel bir portta çalıştırır."""
    uygulama = app_olustur(baslangic_verisi=True)
    sunucu = make_server("127.0.0.1", 0, uygulama)
    is_parcacigi = Thread(target=sunucu.serve_forever, daemon=True)
    is_parcacigi.start()
    yield f"http://127.0.0.1:{sunucu.server_port}"
    sunucu.shutdown()
    sunucu.server_close()


def test_tarayicida_rezervasyon_olustur_ve_filtrele(canli_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{canli_adres}/web/rezervasyonlar")
        expect(sayfa).to_have_title("Rezervasyonlar")
        expect(sayfa.get_by_text("Emir Abacı")).to_be_visible()

        sayfa.get_by_role("link", name="+ Yeni Rezervasyon").click()
        expect(sayfa).to_have_title("Yeni Rezervasyon")

        sayfa.get_by_label("Müşteri Adı").fill("Zeynep Kaya")
        sayfa.get_by_label("Tarih (YYYY-AA-GG)").fill("2026-12-29")
        sayfa.get_by_label("Başlangıç Saati").fill("14")
        sayfa.get_by_label("Bitiş Saati").fill("16")
        sayfa.get_by_role("button", name="Rezervasyon Oluştur").click()

        expect(sayfa).to_have_url(f"{canli_adres}/web/rezervasyonlar")
        expect(sayfa.get_by_text("Zeynep Kaya")).to_be_visible()

        sayfa.get_by_label("Tarih Filtresi").fill("2026-12-29")
        sayfa.get_by_label("Müşteri Ara").fill("Zeynep")
        sayfa.get_by_role("button", name="Filtrele").click()
        expect(sayfa.get_by_text("Zeynep Kaya")).to_be_visible()
        expect(sayfa.get_by_text("Emir Abacı")).to_have_count(0)

        sayfa.get_by_role("link", name="Temizle").click()
        expect(sayfa.get_by_text("Emir Abacı")).to_be_visible()
        tarayici.close()


def test_tarayicida_cakisan_rezervasyon_hata_ve_deger_korunur(
    canli_adres: str,
) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{canli_adres}/web/rezervasyonlar/yeni")
        sayfa.get_by_label("Müşteri Adı").fill("Ali Veli")
        sayfa.get_by_label("Tarih (YYYY-AA-GG)").fill("2026-12-30")
        sayfa.get_by_label("Başlangıç Saati").fill("12")
        sayfa.get_by_label("Bitiş Saati").fill("14")
        sayfa.get_by_role("button", name="Rezervasyon Oluştur").click()
        expect(sayfa).to_have_url(f"{canli_adres}/web/rezervasyonlar")

        sayfa.get_by_role("link", name="+ Yeni Rezervasyon").click()
        sayfa.get_by_label("Müşteri Adı").fill("Ayşe Demir")
        sayfa.get_by_label("Tarih (YYYY-AA-GG)").fill("2026-12-30")
        sayfa.get_by_label("Başlangıç Saati").fill("13")
        sayfa.get_by_label("Bitiş Saati").fill("15")
        sayfa.get_by_role("button", name="Rezervasyon Oluştur").click()

        expect(sayfa).to_have_url(f"{canli_adres}/web/rezervasyonlar/yeni")
        expect(sayfa.locator(".hata")).to_be_visible()
        expect(sayfa.get_by_label("Müşteri Adı")).to_have_value("Ayşe Demir")
        tarayici.close()


def test_tarayicida_rezervasyon_iptal_edilebilir(canli_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{canli_adres}/web/rezervasyonlar/yeni")
        sayfa.get_by_label("Müşteri Adı").fill("Caner Öz")
        sayfa.get_by_label("Tarih (YYYY-AA-GG)").fill("2026-12-28")
        sayfa.get_by_label("Başlangıç Saati").fill("15")
        sayfa.get_by_label("Bitiş Saati").fill("16")
        sayfa.get_by_role("button", name="Rezervasyon Oluştur").click()

        kart = sayfa.locator("li.kart", has_text="Caner Öz")
        expect(kart).to_be_visible()
        expect(kart.get_by_text("[Onaylı]")).to_be_visible()

        kart.get_by_role("button", name="İptal Et").click()
        expect(sayfa).to_have_url(f"{canli_adres}/web/rezervasyonlar")
        guncel_kart = sayfa.locator("li.kart", has_text="Caner Öz")
        expect(guncel_kart.get_by_text("[İptal]")).to_be_visible()
        tarayici.close()


def test_tarayicida_rezervasyon_formundan_menuye_donus(canli_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{canli_adres}/web/rezervasyonlar/yeni")
        sayfa.get_by_role("link", name="Rezervasyonlar", exact=True).click()
        expect(sayfa).to_have_url(f"{canli_adres}/web/rezervasyonlar")
        expect(sayfa.get_by_role("heading", name="Rezervasyonlar")).to_be_visible()

        sayfa.get_by_role("link", name="Tüm Sahalar").click()
        expect(sayfa).to_have_url(f"{canli_adres}/web")
        tarayici.close()


def test_tarayicida_gecersiz_tarih_filtresi_hata_gosterir(canli_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{canli_adres}/web/rezervasyonlar")
        sayfa.get_by_label("Tarih Filtresi").fill("20-12-2026")
        sayfa.get_by_role("button", name="Filtrele").click()
        expect(sayfa.locator(".hata")).to_be_visible()
        expect(sayfa.get_by_text("Geçersiz takvim tarihi girildi.")).to_be_visible()
        tarayici.close()


def test_tarayicida_sqlite_rezervasyon_iptali_ve_saha_silme(tmp_path: Path) -> None:
    db_yolu = str(tmp_path / "e2e_rez.db")
    uygulama = app_olustur(baslangic_verisi=True, veritabani_yolu=db_yolu)
    sunucu = make_server("127.0.0.1", 0, uygulama)
    is_parcacigi = Thread(target=sunucu.serve_forever, daemon=True)
    is_parcacigi.start()
    adres = f"http://127.0.0.1:{sunucu.server_port}"
    try:
        with sync_playwright() as p:
            tarayici = p.chromium.launch()
            sayfa = tarayici.new_page()
            sayfa.goto(f"{adres}/web/rezervasyonlar")
            kart = sayfa.locator("li.kart", has_text="Emir Abacı")
            kart.get_by_role("button", name="İptal Et").click()
            expect(
                sayfa.locator("li.kart", has_text="Emir Abacı").get_by_text("[İptal]")
            ).to_be_visible()

            sayfa.goto(f"{adres}/web/sahalar/1")
            sayfa.get_by_role("button", name="Sahayı Sil").click()
            expect(sayfa).to_have_url(f"{adres}/web")
            expect(sayfa.get_by_text("Merkez Halı Saha")).to_have_count(0)
            tarayici.close()
    finally:
        sunucu.shutdown()
        sunucu.server_close()
