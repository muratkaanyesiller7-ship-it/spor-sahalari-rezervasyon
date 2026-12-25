"""Playwright 101 ile rezervasyon web akışları için uçtan uca (E2E) testler."""

from collections.abc import Iterator
from pathlib import Path
from threading import Thread

import pytest
from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server

from spor_rezervasyon.app import app_olustur


@pytest.fixture(scope="module")
def rez_canli_adres(tmp_path_factory: pytest.TempPathFactory) -> Iterator[str]:
    """SQLite veritabanlı canlı Flask sunucusunu E2E testleri için başlatır."""
    db_yolu = str(Path(tmp_path_factory.mktemp("rez_e2e")) / "e2e.db")
    uygulama = app_olustur(baslangic_verisi=True, db_yolu=db_yolu)
    sunucu = make_server("127.0.0.1", 0, uygulama)
    is_parcacigi = Thread(target=sunucu.serve_forever, daemon=True)
    is_parcacigi.start()
    try:
        yield f"http://127.0.0.1:{sunucu.server_port}"
    finally:
        sunucu.shutdown()
        is_parcacigi.join(timeout=5)


def test_tarayici_rezervasyon_listesi_ve_menu_gecisi(rez_canli_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{rez_canli_adres}/web/rezervasyonlar")
        expect(sayfa).to_have_title("Rezervasyonlar")
        expect(sayfa.get_by_role("heading", name="Rezervasyonlar")).to_be_visible()
        expect(sayfa.get_by_text("Ahmet Yılmaz")).to_be_visible()
        sayfa.get_by_role("link", name="Rezervasyon ekle").click()
        expect(sayfa).to_have_url(f"{rez_canli_adres}/web/rezervasyonlar/yeni")
        expect(sayfa.get_by_role("heading", name="Rezervasyon ekle")).to_be_visible()
        tarayici.close()


def test_tarayici_formla_rezervasyon_ekle_ve_iptal_et(rez_canli_adres: str) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{rez_canli_adres}/web/rezervasyonlar/yeni")
        sayfa.get_by_label("Saha").select_option("2")
        sayfa.get_by_label("Müşteri adı").fill("Emir Abacı E2E")
        sayfa.get_by_label("Tarih").fill("2026-12-28")
        sayfa.get_by_label("Başlangıç saati").fill("14")
        sayfa.get_by_label("Bitiş saati").fill("16")
        sayfa.get_by_role("button", name="Kaydet").click()
        expect(sayfa).to_have_url(f"{rez_canli_adres}/web/rezervasyonlar")
        expect(sayfa.get_by_text("Emir Abacı E2E")).to_be_visible()

        satir = sayfa.locator("li", has_text="Emir Abacı E2E")
        satir.get_by_role("button", name="İptal Et").click()
        expect(sayfa.get_by_text("Emir Abacı E2E")).not_to_be_visible()
        tarayici.close()


def test_tarayici_cakisan_rezervasyon_hata_ve_deger_korur(
    rez_canli_adres: str,
) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{rez_canli_adres}/web/rezervasyonlar/yeni")
        sayfa.get_by_label("Saha").select_option("1")
        sayfa.get_by_label("Müşteri adı").fill("Çakışan Deneme")
        sayfa.get_by_label("Tarih").fill("2026-12-20")
        sayfa.get_by_label("Başlangıç saati").fill("18")
        sayfa.get_by_label("Bitiş saati").fill("20")
        sayfa.get_by_role("button", name="Kaydet").click()
        expect(
            sayfa.get_by_text("Seçilen saat aralığında başka bir rezervasyon var.")
        ).to_be_visible()
        expect(sayfa.get_by_label("Müşteri adı")).to_have_value("Çakışan Deneme")
        tarayici.close()
