"""Spor sahası veri modeli ve doğrulama kuralları."""

import math
from dataclasses import dataclass

GECERLI_SPOR_TURLERI = ("futbol", "basketbol", "tenis", "voleybol")
MIN_SAAT_UCRETI = 50.0
MAX_SAAT_UCRETI = 5000.0
MIN_ACILIS_SAATI = 6
MAX_KAPANIS_SAATI = 24
MIN_SAHA_AD_UZUNLUK = 3
MAX_SAHA_AD_UZUNLUK = 60


@dataclass(frozen=True)
class Saha:
    """Bir spor sahasının temel özelliklerini temsil eder."""

    ad: str
    spor_turu: str
    saatlik_ucret: float
    acilis_saati: int = 8
    kapanis_saati: int = 23
    aktif: bool = True


def saha_adini_dogrula(ad: str) -> str:
    """Saha adını temizler ve uzunluk sınırlarını doğrular."""
    temiz_ad = ad.strip()
    if len(temiz_ad) < MIN_SAHA_AD_UZUNLUK or len(temiz_ad) > MAX_SAHA_AD_UZUNLUK:
        raise ValueError("Saha adı 3 ile 60 karakter arasında olmalıdır.")
    return temiz_ad


def spor_turunu_dogrula(spor_turu: str) -> str:
    """Spor türünü küçük harfe çevirir ve izin verilen türlerde mi kontrol eder."""
    temiz_tur = spor_turu.strip().lower()
    if temiz_tur not in GECERLI_SPOR_TURLERI:
        raise ValueError("Geçersiz spor türü seçildi.")
    return temiz_tur


def saatlik_ucreti_dogrula(ucret: float) -> float:
    """Saatlik ücreti sınırlar içinde doğrular ve iki basamağa yuvarlar."""
    if isinstance(ucret, bool) or not math.isfinite(ucret):
        raise ValueError("Saatlik ücret geçerli bir sayı olmalıdır.")
    if ucret < MIN_SAAT_UCRETI or ucret > MAX_SAAT_UCRETI:
        raise ValueError("Saatlik ücret 50 ile 5000 TL arasında olmalıdır.")
    return round(float(ucret), 2)


def calisma_saatlerini_dogrula(
    acilis_saati: int,
    kapanis_saati: int,
) -> tuple[int, int]:
    """Açılış ve kapanış saatlerinin geçerli aralıkta olduğunu doğrular."""
    if isinstance(acilis_saati, bool) or isinstance(kapanis_saati, bool):
        raise ValueError("Çalışma saatleri tam sayı olmalıdır.")
    if acilis_saati < MIN_ACILIS_SAATI or kapanis_saati > MAX_KAPANIS_SAATI:
        raise ValueError("Çalışma saatleri 06 ile 24 arasında olmalıdır.")
    if acilis_saati >= kapanis_saati:
        raise ValueError("Açılış saati kapanış saatinden küçük olmalıdır.")
    return (acilis_saati, kapanis_saati)


def saha_olustur(
    ad: str,
    spor_turu: str,
    saatlik_ucret: float,
    acilis_saati: int = 8,
    kapanis_saati: int = 23,
    aktif: bool = True,
) -> Saha:
    """Tüm alanları doğrulayarak yeni bir Saha nesnesi döndürür."""
    temiz_ad = saha_adini_dogrula(ad)
    temiz_tur = spor_turunu_dogrula(spor_turu)
    dogru_ucret = saatlik_ucreti_dogrula(saatlik_ucret)
    acilis, kapanis = calisma_saatlerini_dogrula(acilis_saati, kapanis_saati)
    return Saha(
        ad=temiz_ad,
        spor_turu=temiz_tur,
        saatlik_ucret=dogru_ucret,
        acilis_saati=acilis,
        kapanis_saati=kapanis,
        aktif=aktif,
    )


def saha_sozluge_cevir(saha: Saha, saha_id: int | None = None) -> dict[str, object]:
    """Saha nesnesini JSON uyumlu sözlüğe dönüştürür."""
    veri: dict[str, object] = {
        "ad": saha.ad,
        "spor_turu": saha.spor_turu,
        "saatlik_ucret": saha.saatlik_ucret,
        "acilis_saati": saha.acilis_saati,
        "kapanis_saati": saha.kapanis_saati,
        "aktif": saha.aktif,
    }
    if saha_id is not None:
        return {"id": saha_id, **veri}
    return veri
