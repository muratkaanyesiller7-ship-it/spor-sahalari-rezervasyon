"""Rezervasyon kuralları, saat çakışması ve ücret hesaplama modülü."""

from dataclasses import dataclass
from datetime import date

from spor_rezervasyon.saha import Saha

MIN_MUSTERI_AD_UZUNLUK = 2
MAX_MUSTERI_AD_UZUNLUK = 60
MIN_SURE_SAAT = 1
MAX_SURE_SAAT = 4


@dataclass(frozen=True)
class Rezervasyon:
    """Bir saha rezervasyonunu temsil eder."""

    saha_id: int
    musteri_adi: str
    tarih: str
    baslangic_saati: int
    bitis_saati: int
    toplam_ucret: float
    durum: str = "onayli"


def musteri_adini_dogrula(musteri_adi: str) -> str:
    """Müşteri adını temizler ve uzunluk sınırlarını doğrular."""
    temiz_ad = musteri_adi.strip()
    if len(temiz_ad) < MIN_MUSTERI_AD_UZUNLUK or len(temiz_ad) > MAX_MUSTERI_AD_UZUNLUK:
        raise ValueError("Müşteri adı 2 ile 60 karakter arasında olmalıdır.")
    return temiz_ad


def tarihi_dogrula(tarih: str) -> str:
    """Tarihin YYYY-AA-GG formatında geçerli bir gün olduğunu doğrular."""
    temiz_tarih = tarih.strip()
    if len(temiz_tarih) != 10:
        raise ValueError("Tarih YYYY-AA-GG formatında olmalıdır.")
    try:
        date.fromisoformat(temiz_tarih)
    except ValueError as hata:
        raise ValueError("Geçersiz takvim tarihi girildi.") from hata
    return temiz_tarih


def rezervasyon_saatlerini_dogrula(
    baslangic_saati: int,
    bitis_saati: int,
    acilis_saati: int,
    kapanis_saati: int,
) -> tuple[int, int]:
    """Rezervasyon saatlerinin saha saatleri ve süre sınırında olduğunu doğrular."""
    if isinstance(baslangic_saati, bool) or isinstance(bitis_saati, bool):
        raise ValueError("Rezervasyon saatleri tam sayı olmalıdır.")
    if baslangic_saati < acilis_saati or bitis_saati > kapanis_saati:
        raise ValueError("Rezervasyon sahanın çalışma saatleri içinde olmalıdır.")
    sure = bitis_saati - baslangic_saati
    if sure < MIN_SURE_SAAT or sure > MAX_SURE_SAAT:
        raise ValueError("Rezervasyon süresi 1 ile 4 saat arasında olmalıdır.")
    return (baslangic_saati, bitis_saati)


def ucret_hesapla(
    saatlik_ucret: float,
    baslangic_saati: int,
    bitis_saati: int,
) -> float:
    """Saat farkına göre toplam rezervasyon ücretini hesaplar."""
    if bitis_saati <= baslangic_saati:
        raise ValueError("Bitiş saati başlangıç saatinden büyük olmalıdır.")
    return round(saatlik_ucret * (bitis_saati - baslangic_saati), 2)


def saatler_cakisiyor_mu(
    baslangic_a: int,
    bitis_a: int,
    baslangic_b: int,
    bitis_b: int,
) -> bool:
    """İki yarı-açık saat aralığının [baslangic, bitis) kesişip kesişmediğini döner."""
    return baslangic_a < bitis_b and baslangic_b < bitis_a


def cakisan_rezervasyon_var_mi(
    saha_id: int,
    tarih: str,
    baslangic_saati: int,
    bitis_saati: int,
    mevcutlar: list[Rezervasyon],
) -> bool:
    """Aynı saha ve günde iptal edilmemiş çakışan rezervasyon var mı kontrol eder."""
    for kayit in mevcutlar:
        ayni_saha_ve_gun = (
            kayit.durum != "iptal" and kayit.saha_id == saha_id and kayit.tarih == tarih
        )
        if ayni_saha_ve_gun and saatler_cakisiyor_mu(
            baslangic_saati,
            bitis_saati,
            kayit.baslangic_saati,
            kayit.bitis_saati,
        ):
            return True
    return False


def rezervasyon_olustur(
    saha_id: int,
    saha: Saha,
    musteri_adi: str,
    tarih: str,
    baslangic_saati: int,
    bitis_saati: int,
    mevcutlar: list[Rezervasyon] | None = None,
) -> Rezervasyon:
    """Tüm kuralları denetleyerek yeni bir Rezervasyon nesnesi oluşturur."""
    if not saha.aktif:
        raise ValueError("Pasif durumdaki sahaya rezervasyon yapılamaz.")
    temiz_musteri = musteri_adini_dogrula(musteri_adi)
    temiz_tarih = tarihi_dogrula(tarih)
    baslangic, bitis = rezervasyon_saatlerini_dogrula(
        baslangic_saati,
        bitis_saati,
        saha.acilis_saati,
        saha.kapanis_saati,
    )
    kayitlar = mevcutlar or []
    if cakisan_rezervasyon_var_mi(saha_id, temiz_tarih, baslangic, bitis, kayitlar):
        raise ValueError("Seçilen saat aralığında başka bir rezervasyon var.")
    toplam = ucret_hesapla(saha.saatlik_ucret, baslangic, bitis)
    return Rezervasyon(
        saha_id=saha_id,
        musteri_adi=temiz_musteri,
        tarih=temiz_tarih,
        baslangic_saati=baslangic,
        bitis_saati=bitis,
        toplam_ucret=toplam,
    )


def rezervasyon_sozluge_cevir(
    rezervasyon: Rezervasyon,
    rezervasyon_id: int | None = None,
) -> dict[str, object]:
    """Rezervasyon nesnesini JSON uyumlu sözlüğe dönüştürür."""
    veri: dict[str, object] = {
        "saha_id": rezervasyon.saha_id,
        "musteri_adi": rezervasyon.musteri_adi,
        "tarih": rezervasyon.tarih,
        "baslangic_saati": rezervasyon.baslangic_saati,
        "bitis_saati": rezervasyon.bitis_saati,
        "toplam_ucret": rezervasyon.toplam_ucret,
        "durum": rezervasyon.durum,
    }
    if rezervasyon_id is not None:
        return {"id": rezervasyon_id, **veri}
    return veri
