"""Playwright 101 ile rezervasyon web akışları için uçtan uca (E2E) testler."""

from collections.abc import Iterator
from pathlib import Path
from threading import Thread

import pytest
from flask import Flask
from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server

from spor_rezervasyon.app import app_olustur


def _rez_sunucu_calistir(uygulama: Flask) -> Iterator[str]:
    """Rezervasyon E2E testleri için Flask sunucusunu arka planda açar."""
    sunucu = make_server("127.0.0.1", 0, uygulama)
    is_parcacigi = Thread(target=sunucu.serve_forever, daemon=True)
    is_parcacigi.start()
    try:
        yield f"http://127.0.0.1:{sunucu.server_port}"
    finally:
        sunucu.shutdown()
        is_parcacigi.join(timeout=5)


@pytest.fixture(scope="module")
def rez_canli_adres(tmp_path_factory: pytest.TempPathFactory) -> Iterator[str]:
    """SQLite veritabanlı canlı Flask sunucusunu E2E testleri için başlatır."""
    db_yolu = str(Path(tmp_path_factory.mktemp("rez_e2e")) / "e2e.db")
    yield from _rez_sunucu_calistir(app_olustur(baslangic_verisi=True, db_yolu=db_yolu))


@pytest.fixture(scope="module")
def rez_bos_adres(tmp_path_factory: pytest.TempPathFactory) -> Iterator[str]:
    """Boş başlangıç verili SQLite sunucusunu liste durumu testi için başlatır."""
    db_yolu = str(Path(tmp_path_factory.mktemp("rez_bos_e2e")) / "bos.db")
    yield from _rez_sunucu_calistir(
        app_olustur(baslangic_verisi=False, db_yolu=db_yolu)
    )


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


def test_tarayici_bos_rezervasyon_listesi_ve_menu_donusu(
    rez_bos_adres: str,
) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{rez_bos_adres}/web/rezervasyonlar")
        expect(sayfa.get_by_text("Henüz kayıtlı rezervasyon yok.")).to_be_visible()
        sayfa.get_by_role("link", name="Rezervasyon ekle").click()
        expect(sayfa).to_have_url(f"{rez_bos_adres}/web/rezervasyonlar/yeni")
        sayfa.get_by_role("link", name="Rezervasyonlar").click()
        expect(sayfa).to_have_url(f"{rez_bos_adres}/web/rezervasyonlar")
        sayfa.get_by_role("link", name="Tüm Sahalar").click()
        expect(sayfa).to_have_url(f"{rez_bos_adres}/web")
        tarayici.close()


def test_tarayici_rezervasyon_ucret_hesabi_ve_codegen_akisi(
    rez_canli_adres: str,
) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{rez_canli_adres}/web/rezervasyonlar/yeni")
        sayfa.get_by_label("Saha").select_option("3")
        sayfa.get_by_role("textbox", name="Müşteri adı").fill("Deniz Kaya")
        sayfa.get_by_role("textbox", name="Tarih").fill("2026-12-29")
        sayfa.get_by_role("textbox", name="Başlangıç saati").fill("10")
        sayfa.get_by_role("textbox", name="Bitiş saati").fill("12")
        sayfa.get_by_role("button", name="Kaydet").click()
        expect(sayfa).to_have_url(f"{rez_canli_adres}/web/rezervasyonlar")
        satir = sayfa.locator("li", has_text="Deniz Kaya")
        expect(satir).to_be_visible()
        expect(satir).to_contain_text("900.0 TL")
        satir.get_by_role("button", name="İptal Et").click()
        expect(sayfa.get_by_text("Deniz Kaya")).not_to_be_visible()
        tarayici.close()


def test_tarayici_gecersiz_tarih_hata_ve_tum_alanlari_korur(
    rez_canli_adres: str,
) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{rez_canli_adres}/web/rezervasyonlar/yeni")
        sayfa.get_by_label("Saha").select_option("2")
        sayfa.get_by_label("Müşteri adı").fill("Kaan Yıldız")
        sayfa.get_by_label("Tarih").fill("2026-02-30")
        sayfa.get_by_label("Başlangıç saati").fill("11")
        sayfa.get_by_label("Bitiş saati").fill("13")
        sayfa.get_by_role("button", name="Kaydet").click()
        expect(sayfa.get_by_text("Geçersiz takvim tarihi girildi.")).to_be_visible()
        expect(sayfa.get_by_label("Saha")).to_have_value("2")
        expect(sayfa.get_by_label("Müşteri adı")).to_have_value("Kaan Yıldız")
        expect(sayfa.get_by_label("Tarih")).to_have_value("2026-02-30")
        expect(sayfa.get_by_label("Başlangıç saati")).to_have_value("11")
        expect(sayfa.get_by_label("Bitiş saati")).to_have_value("13")
        tarayici.close()


def test_tarayici_calisma_saati_disi_rezervasyon_hata_verir(
    rez_canli_adres: str,
) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{rez_canli_adres}/web/rezervasyonlar/yeni")
        sayfa.get_by_label("Saha").select_option("2")
        sayfa.get_by_label("Müşteri adı").fill("Mert Demir")
        sayfa.get_by_label("Tarih").fill("2026-12-30")
        sayfa.get_by_label("Başlangıç saati").fill("20")
        sayfa.get_by_label("Bitiş saati").fill("23")
        sayfa.get_by_role("button", name="Kaydet").click()
        expect(
            sayfa.get_by_text("Rezervasyon sahanın çalışma saatleri içinde olmalıdır.")
        ).to_be_visible()
        expect(sayfa.get_by_label("Müşteri adı")).to_have_value("Mert Demir")
        tarayici.close()


def test_tarayici_yeni_sahaya_rezervasyon_uc_uca_akisi(
    rez_canli_adres: str,
) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{rez_canli_adres}/web")
        sayfa.get_by_role("link", name="Saha ekle").click()
        sayfa.get_by_label("Ad").fill("Güney Voleybol Salonu")
        sayfa.get_by_label("Spor türü").fill("voleybol")
        sayfa.get_by_label("Saatlik ücret").fill("500")
        sayfa.get_by_label("Açılış saati").fill("9")
        sayfa.get_by_label("Kapanış saati").fill("21")
        sayfa.get_by_role("button", name="Kaydet").click()
        expect(
            sayfa.get_by_role("heading", name="Güney Voleybol Salonu")
        ).to_be_visible()

        sayfa.get_by_role("link", name="Rezervasyon ekle").click()
        sayfa.get_by_label("Saha").select_option(label="Güney Voleybol Salonu")
        sayfa.get_by_label("Müşteri adı").fill("Selin Demir")
        sayfa.get_by_label("Tarih").fill("2026-12-31")
        sayfa.get_by_label("Başlangıç saati").fill("15")
        sayfa.get_by_label("Bitiş saati").fill("17")
        sayfa.get_by_role("button", name="Kaydet").click()
        expect(sayfa).to_have_url(f"{rez_canli_adres}/web/rezervasyonlar")
        satir = sayfa.locator("li", has_text="Selin Demir")
        expect(satir).to_be_visible()
        expect(satir).to_contain_text("1000.0 TL")
        satir.get_by_role("button", name="İptal Et").click()
        expect(sayfa.get_by_text("Selin Demir")).not_to_be_visible()
        tarayici.close()


def test_tarayici_rezervasyon_xss_metni_guvenli_gorunur(
    rez_canli_adres: str,
) -> None:
    with sync_playwright() as p:
        tarayici = p.chromium.launch()
        sayfa = tarayici.new_page()
        sayfa.goto(f"{rez_canli_adres}/web/rezervasyonlar/yeni")
        sayfa.get_by_label("Saha").select_option("2")
        sayfa.get_by_label("Müşteri adı").fill("<script>alert('xss')</script>")
        sayfa.get_by_label("Tarih").fill("2026-12-31")
        sayfa.get_by_label("Başlangıç saati").fill("10")
        sayfa.get_by_label("Bitiş saati").fill("11")
        sayfa.get_by_role("button", name="Kaydet").click()
        satir = sayfa.locator("li", has_text="<script>alert('xss')</script>")
        expect(satir).to_be_visible()
        satir.get_by_role("button", name="İptal Et").click()
        expect(sayfa.get_by_text("<script>alert('xss')</script>")).not_to_be_visible()
        tarayici.close()
