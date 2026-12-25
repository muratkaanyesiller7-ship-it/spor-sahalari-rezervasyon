"""Playwright 101 ile spor sahası web sayfaları için uçtan uca (E2E) testler."""

from collections.abc import Iterator
from threading import Thread

import pytest
from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server

from spor_rezervasyon.app import app_olustur


@pytest.fixture(scope="module")
def canli_adres() -> Iterator[str]:
    """E2E testleri boyunca arka planda gerçek bir Flask sunucusu çalıştırır."""
    uygulama = app_olustur(baslangic_verisi=True)
    sunucu = make_server("127.0.0.1", 0, uygulama)
    is_parcacigi = Thread(target=sunucu.serve_forever, daemon=True)
    is_parcacigi.start()
    try:
        yield f"http://127.0.0.1:{sunucu.server_port}"
    finally:
        sunucu.shutdown()
        is_parcacigi.join(timeout=5)


def test_tarayici_ana_sayfa_ve_baslik(canli_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{canli_adres}/web")
        expect(sayfa).to_have_title("Spor Sahaları")
        expect(sayfa.get_by_role("heading", name="Spor Sahaları")).to_be_visible()
        expect(sayfa.get_by_role("link", name="Merkez Halı Saha")).to_be_visible()
        tarayici.close()


def test_tarayici_saha_ekle_baglantisi_ve_donus(canli_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{canli_adres}/web")
        sayfa.get_by_role("link", name="Saha ekle").click()
        expect(sayfa).to_have_url(f"{canli_adres}/web/sahalar/yeni")
        expect(sayfa.get_by_role("heading", name="Saha ekle")).to_be_visible()
        sayfa.get_by_role("link", name="Tüm Sahalar").click()
        expect(sayfa).to_have_url(f"{canli_adres}/web")
        tarayici.close()


def test_tarayici_formla_saha_ekle(canli_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{canli_adres}/web/sahalar/yeni")
        sayfa.get_by_label("Ad").fill("Kuzey Tenis Kortu")
        sayfa.get_by_label("Spor türü").fill("tenis")
        sayfa.get_by_label("Saatlik ücret").fill("475")
        sayfa.get_by_role("button", name="Kaydet").click()
        expect(sayfa.get_by_role("heading", name="Kuzey Tenis Kortu")).to_be_visible()
        expect(sayfa.get_by_text("Spor türü: tenis")).to_be_visible()
        tarayici.close()


def test_tarayici_hatali_form_mesaj_ve_deger_korur(canli_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{canli_adres}/web/sahalar/yeni")
        sayfa.get_by_label("Ad").fill("ab")
        sayfa.get_by_label("Spor türü").fill("futbol")
        sayfa.get_by_label("Saatlik ücret").fill("550")
        sayfa.get_by_role("button", name="Kaydet").click()
        expect(
            sayfa.get_by_text("Saha adı 3 ile 60 karakter arasında olmalıdır.")
        ).to_be_visible()
        expect(sayfa.get_by_label("Spor türü")).to_have_value("futbol")
        expect(sayfa.get_by_label("Saatlik ücret")).to_have_value("550")
        tarayici.close()


def test_tarayici_saha_silme_akisi(canli_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{canli_adres}/web/sahalar/yeni")
        sayfa.get_by_label("Ad").fill("Geçici Salon")
        sayfa.get_by_label("Spor türü").fill("voleybol")
        sayfa.get_by_label("Saatlik ücret").fill("400")
        sayfa.get_by_role("button", name="Kaydet").click()
        expect(sayfa.get_by_role("heading", name="Geçici Salon")).to_be_visible()
        sayfa.get_by_role("button", name="Sil").click()
        expect(sayfa).to_have_url(f"{canli_adres}/web")
        expect(sayfa.get_by_role("link", name="Geçici Salon")).not_to_be_visible()
        tarayici.close()
