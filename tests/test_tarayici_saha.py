"""Playwright 101 ile spor sahası web sayfaları için uçtan uca (E2E) testler."""

from collections.abc import Iterator
from pathlib import Path
from threading import Thread

import pytest
from flask import Flask
from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server

from spor_rezervasyon.app import app_olustur


def _sunucu_calistir(uygulama: Flask) -> Iterator[str]:
    """Verilen Flask uygulamasını rastgele boş bir portta arka planda çalıştırır."""
    sunucu = make_server("127.0.0.1", 0, uygulama)
    is_parcacigi = Thread(target=sunucu.serve_forever, daemon=True)
    is_parcacigi.start()
    try:
        yield f"http://127.0.0.1:{sunucu.server_port}"
    finally:
        sunucu.shutdown()
        is_parcacigi.join(timeout=5)


@pytest.fixture(scope="module")
def canli_adres() -> Iterator[str]:
    """E2E testleri boyunca arka planda gerçek bir Flask sunucusu çalıştırır."""
    yield from _sunucu_calistir(app_olustur(baslangic_verisi=True))


@pytest.fixture(scope="module")
def sqlite_saha_adres(tmp_path_factory: pytest.TempPathFactory) -> Iterator[str]:
    """SQLite veritabanlı canlı Flask sunucusunu saha E2E testleri için açar."""
    db_yolu = str(Path(tmp_path_factory.mktemp("saha_e2e")) / "saha.db")
    yield from _sunucu_calistir(app_olustur(baslangic_verisi=True, db_yolu=db_yolu))


@pytest.fixture(scope="module")
def bos_saha_adres(tmp_path_factory: pytest.TempPathFactory) -> Iterator[str]:
    """Boş başlangıçlı SQLite Flask sunucusunu liste durumu testi için açar."""
    db_yolu = str(Path(tmp_path_factory.mktemp("saha_bos_e2e")) / "bos.db")
    yield from _sunucu_calistir(app_olustur(baslangic_verisi=False, db_yolu=db_yolu))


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


def test_tarayici_saha_detay_sayfasi_ve_geri_donus(canli_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{canli_adres}/web")
        sayfa.get_by_role("link", name="Merkez Halı Saha").click()
        expect(sayfa).to_have_url(f"{canli_adres}/web/sahalar/1")
        expect(sayfa).to_have_title("Merkez Halı Saha")
        expect(sayfa.get_by_role("heading", name="Merkez Halı Saha")).to_be_visible()
        expect(sayfa.get_by_text("Spor türü: futbol")).to_be_visible()
        expect(sayfa.get_by_text("Saatlik ücret: 800.0 TL")).to_be_visible()
        expect(sayfa.get_by_text("Çalışma saatleri: 8:00 - 23:00")).to_be_visible()
        expect(sayfa.get_by_text("Durum: Aktif")).to_be_visible()
        sayfa.get_by_role("link", name="Sahalara dön").click()
        expect(sayfa).to_have_url(f"{canli_adres}/web")
        tarayici.close()


def test_tarayici_olmayan_saha_404_sayfasi(canli_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{canli_adres}/web/sahalar/9999")
        expect(sayfa).to_have_title("Bulunamadı")
        expect(sayfa.get_by_role("heading", name="Saha bulunamadı")).to_be_visible()
        expect(
            sayfa.get_by_text("Aradığınız spor sahası sistemde kayıtlı değil.")
        ).to_be_visible()
        sayfa.get_by_role("link", name="Sahalara dön").click()
        expect(sayfa).to_have_url(f"{canli_adres}/web")
        tarayici.close()


def test_tarayici_codegen_ile_saha_ekle_ve_listede_gor(canli_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{canli_adres}/web")
        sayfa.get_by_role("link", name="Saha ekle").click()
        sayfa.get_by_role("textbox", name="Ad").fill("Doğu Basketbol Sahası")
        sayfa.get_by_role("textbox", name="Spor türü").fill("basketbol")
        sayfa.get_by_role("textbox", name="Saatlik ücret").fill("600")
        sayfa.get_by_role("textbox", name="Açılış saati").fill("9")
        sayfa.get_by_role("textbox", name="Kapanış saati").fill("21")
        sayfa.get_by_role("button", name="Kaydet").click()
        expect(
            sayfa.get_by_role("heading", name="Doğu Basketbol Sahası")
        ).to_be_visible()
        expect(sayfa.get_by_text("Çalışma saatleri: 9:00 - 21:00")).to_be_visible()
        sayfa.get_by_role("link", name="Tüm Sahalar").click()
        expect(sayfa.get_by_role("link", name="Doğu Basketbol Sahası")).to_be_visible()
        tarayici.close()


def test_tarayici_hatali_calisma_saati_degerleri_korur(canli_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{canli_adres}/web/sahalar/yeni")
        sayfa.get_by_label("Ad").fill("Akşam Sahası")
        sayfa.get_by_label("Spor türü").fill("basketbol")
        sayfa.get_by_label("Saatlik ücret").fill("500")
        sayfa.get_by_label("Açılış saati").fill("22")
        sayfa.get_by_label("Kapanış saati").fill("10")
        sayfa.get_by_role("button", name="Kaydet").click()
        expect(
            sayfa.get_by_text("Açılış saati kapanış saatinden küçük olmalıdır.")
        ).to_be_visible()
        expect(sayfa.get_by_label("Ad")).to_have_value("Akşam Sahası")
        expect(sayfa.get_by_label("Spor türü")).to_have_value("basketbol")
        expect(sayfa.get_by_label("Saatlik ücret")).to_have_value("500")
        expect(sayfa.get_by_label("Açılış saati")).to_have_value("22")
        expect(sayfa.get_by_label("Kapanış saati")).to_have_value("10")
        tarayici.close()


def test_tarayici_sqlite_saha_ekle_detay_ve_sil(sqlite_saha_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{sqlite_saha_adres}/web/sahalar/yeni")
        sayfa.get_by_label("Ad").fill("SQLite Tenis Kortu")
        sayfa.get_by_label("Spor türü").fill("tenis")
        sayfa.get_by_label("Saatlik ücret").fill("420")
        sayfa.get_by_role("button", name="Kaydet").click()
        sayfa.get_by_role("link", name="Tüm Sahalar").click()
        sayfa.get_by_role("link", name="SQLite Tenis Kortu").click()
        expect(sayfa.get_by_role("heading", name="SQLite Tenis Kortu")).to_be_visible()
        sayfa.get_by_role("button", name="Sil").click()
        expect(sayfa).to_have_url(f"{sqlite_saha_adres}/web")
        expect(sayfa.get_by_role("link", name="SQLite Tenis Kortu")).not_to_be_visible()
        tarayici.close()


def test_tarayici_bos_saha_listesi_ve_menu_gecisi(bos_saha_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{bos_saha_adres}/web")
        expect(sayfa.get_by_text("Henüz kayıtlı saha yok.")).to_be_visible()
        sayfa.get_by_role("link", name="Rezervasyonlar").click()
        expect(sayfa).to_have_url(f"{bos_saha_adres}/web/rezervasyonlar")
        expect(sayfa.get_by_text("Henüz kayıtlı rezervasyon yok.")).to_be_visible()
        tarayici.close()
