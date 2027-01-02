"""Saha web arayüzü için Playwright uçtan uca (E2E) tarayıcı testleri."""

from collections.abc import Iterator
from pathlib import Path
from threading import Thread

import pytest
from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server

from spor_rezervasyon.app import app_olustur


@pytest.fixture
def canli_adres() -> Iterator[str]:
    """Her E2E testi için izole canlı Flask sunucusu başlatır."""
    uygulama = app_olustur(baslangic_verisi=True)
    sunucu = make_server("127.0.0.1", 0, uygulama)
    is_parcacigi = Thread(target=sunucu.serve_forever, daemon=True)
    is_parcacigi.start()
    yield f"http://127.0.0.1:{sunucu.server_port}"
    sunucu.shutdown()
    sunucu.server_close()


def test_playwright_sahalar_ana_sayfa_ve_filtre(canli_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{canli_adres}/web")
        expect(sayfa).to_have_title("Spor Sahaları")
        expect(sayfa.get_by_role("heading", name="Spor Sahaları")).to_be_visible()
        expect(sayfa.get_by_text("Merkez Halı Saha")).to_be_visible()

        sayfa.get_by_role("link", name="tenis", exact=True).click()
        expect(sayfa).to_have_url(f"{canli_adres}/web?spor_turu=tenis")
        expect(sayfa.get_by_text("Açık Tenis Kortu")).to_be_visible()
        tarayici.close()


def test_playwright_formla_yeni_saha_ekle_ve_sil(canli_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{canli_adres}/web")

        sayfa.get_by_role("link", name="+ Yeni Saha Ekle").click()
        expect(sayfa).to_have_url(f"{canli_adres}/web/sahalar/yeni")
        sayfa.get_by_label("Saha Adı").fill("Playwright Voleybol Kortu")
        sayfa.get_by_label("Spor Türü").select_option("voleybol")
        sayfa.get_by_label("Saatlik Ücret (TL)").fill("520")
        sayfa.get_by_role("button", name="Kaydet").click()

        expect(
            sayfa.get_by_role("heading", name="Playwright Voleybol Kortu")
        ).to_be_visible()
        sayfa.get_by_role("button", name="Sahayı Sil").click()
        expect(sayfa).to_have_url(f"{canli_adres}/web")
        expect(sayfa.get_by_text("Playwright Voleybol Kortu")).to_have_count(0)
        tarayici.close()


def test_playwright_hatali_saha_formu_degeri_korur(canli_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{canli_adres}/web/sahalar/yeni")
        sayfa.get_by_label("Saha Adı").fill("A")
        sayfa.get_by_label("Saatlik Ücret (TL)").fill("500")
        sayfa.get_by_role("button", name="Kaydet").click()

        expect(sayfa.get_by_text("3 ile 60 karakter")).to_be_visible()
        expect(sayfa.get_by_label("Saha Adı")).to_have_value("A")
        expect(sayfa.get_by_label("Saatlik Ücret (TL)")).to_have_value("500")
        tarayici.close()


def test_playwright_menuden_ana_sayfaya_ve_detaya_gecis(canli_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{canli_adres}/web/sahalar/yeni")
        sayfa.get_by_role("link", name="Tüm Sahalar").click()
        expect(sayfa).to_have_url(f"{canli_adres}/web")
        expect(sayfa.get_by_role("heading", name="Spor Sahaları")).to_be_visible()

        sayfa.get_by_role("link", name="Merkez Halı Saha").click()
        expect(sayfa).to_have_url(f"{canli_adres}/web/sahalar/1")
        expect(sayfa.get_by_text("Emir Abacı")).to_be_visible()
        sayfa.get_by_role("link", name="Sahalara dön").click()
        expect(sayfa).to_have_url(f"{canli_adres}/web")
        tarayici.close()


def test_playwright_aktif_rezervasyonlu_saha_silinemez(canli_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{canli_adres}/web/sahalar/1")
        sayfa.get_by_role("button", name="Sahayı Sil").click()
        expect(sayfa.locator(".hata")).to_be_visible()
        expect(
            sayfa.get_by_text("Aktif rezervasyonu olan saha silinemez.")
        ).to_be_visible()
        tarayici.close()


def test_playwright_sqlite_ile_saha_ekleme_kalicidir(tmp_path: Path) -> None:
    db_yolu = str(tmp_path / "e2e_saha.db")
    uygulama = app_olustur(baslangic_verisi=True, veritabani_yolu=db_yolu)
    sunucu = make_server("127.0.0.1", 0, uygulama)
    is_parcacigi = Thread(target=sunucu.serve_forever, daemon=True)
    is_parcacigi.start()
    adres = f"http://127.0.0.1:{sunucu.server_port}"
    try:
        with sync_playwright() as p:
            tarayici = p.chromium.launch()
            sayfa = tarayici.new_page()
            sayfa.goto(f"{adres}/web/sahalar/yeni")
            sayfa.get_by_label("Saha Adı").fill("SQLite E2E Sahası")
            sayfa.get_by_label("Spor Türü").select_option("futbol")
            sayfa.get_by_label("Saatlik Ücret (TL)").fill("620")
            sayfa.get_by_role("button", name="Kaydet").click()
            expect(
                sayfa.get_by_role("heading", name="SQLite E2E Sahası")
            ).to_be_visible()
            tarayici.close()
    finally:
        sunucu.shutdown()
        sunucu.server_close()

    tekrar = app_olustur(baslangic_verisi=True, veritabani_yolu=db_yolu).test_client()
    assert "SQLite E2E Sahası" in tekrar.get("/web").get_data(as_text=True)
