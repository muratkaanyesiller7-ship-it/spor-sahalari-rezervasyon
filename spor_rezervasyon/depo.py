"""Uygulama içi bellek tabanlı veri deposu."""

from dataclasses import dataclass, field, replace

from spor_rezervasyon.rezervasyon import Rezervasyon, rezervasyon_olustur
from spor_rezervasyon.saha import Saha, saha_olustur

BASLANGIC_SAHALARI: tuple[tuple[str, str, float, int, int], ...] = (
    ("Merkez Halı Saha", "futbol", 800.0, 8, 23),
    ("Olimpik Basketbol Salonu", "basketbol", 650.0, 9, 22),
    ("Açık Tenis Kortu", "tenis", 450.0, 7, 21),
)

BASLANGIC_REZERVASYONLARI: tuple[tuple[int, str, str, int, int], ...] = (
    (1, "Emir Abacı", "2026-12-20", 18, 20),
)


def _rezervasyon_uygun_mu(
    rezervasyon: Rezervasyon,
    saha_id: int | None,
    tarih: str | None,
) -> bool:
    """Rezervasyonun saha ve tarih filtrelerine uyup uymadığını döndürür."""
    saha_uygun = saha_id is None or rezervasyon.saha_id == saha_id
    tarih_uygun = tarih is None or rezervasyon.tarih == tarih.strip()
    return saha_uygun and tarih_uygun


@dataclass
class VeriDeposu:
    """Sahaları ve rezervasyonları bellek üzerinde kimlik numarasıyla saklar."""

    sahalar: dict[int, Saha] = field(default_factory=dict)
    sonraki_saha_id: int = 1
    rezervasyonlar: dict[int, Rezervasyon] = field(default_factory=dict)
    sonraki_rezervasyon_id: int = 1

    def saha_ekle(self, saha: Saha) -> int:
        """Yeni bir sahayı depoya ekler ve atanan kimliği döndürür."""
        saha_id = self.sonraki_saha_id
        self.sahalar[saha_id] = saha
        self.sonraki_saha_id += 1
        return saha_id

    def saha_getir(self, saha_id: int) -> Saha | None:
        """Kimlik numarasına göre sahayı bulur, yoksa None döndürür."""
        return self.sahalar.get(saha_id)

    def sahalari_listele(self, spor_turu: str | None = None) -> list[tuple[int, Saha]]:
        """Tüm sahaları veya belirli spor türüne ait sahaları sıralı döndürür."""
        kayitlar = list(self.sahalar.items())
        if spor_turu is None:
            return kayitlar
        aranan = spor_turu.strip().lower()
        return [(sid, saha) for sid, saha in kayitlar if saha.spor_turu == aranan]

    def saha_guncelle(self, saha_id: int, guncel_saha: Saha) -> bool:
        """Var olan saha kaydını günceller."""
        if saha_id not in self.sahalar:
            return False
        self.sahalar[saha_id] = guncel_saha
        return True

    def saha_sil(self, saha_id: int) -> bool:
        """Belirtilen sahayı ve iptal edilmiş rezervasyonlarını depodan siler."""
        if saha_id not in self.sahalar:
            return False
        self.rezervasyonlar = {
            rid: rez
            for rid, rez in self.rezervasyonlar.items()
            if not (rez.saha_id == saha_id and rez.durum == "iptal")
        }
        del self.sahalar[saha_id]
        return True

    def rezervasyon_ekle(self, rezervasyon: Rezervasyon) -> int:
        """Yeni bir rezervasyonu depoya ekler ve atanan kimliği döndürür."""
        rezervasyon_id = self.sonraki_rezervasyon_id
        self.rezervasyonlar[rezervasyon_id] = rezervasyon
        self.sonraki_rezervasyon_id += 1
        return rezervasyon_id

    def rezervasyon_getir(self, rezervasyon_id: int) -> Rezervasyon | None:
        """Kimlik numarasına göre rezervasyonu bulur, yoksa None döndürür."""
        return self.rezervasyonlar.get(rezervasyon_id)

    def rezervasyonlari_listele(
        self,
        saha_id: int | None = None,
        tarih: str | None = None,
    ) -> list[tuple[int, Rezervasyon]]:
        """Rezervasyonları isteğe bağlı saha veya tarih filtresiyle döndürür."""
        return [
            (rid, rez)
            for rid, rez in self.rezervasyonlar.items()
            if _rezervasyon_uygun_mu(rez, saha_id, tarih)
        ]

    def rezervasyon_guncelle(
        self,
        rezervasyon_id: int,
        guncel_rez: Rezervasyon,
    ) -> bool:
        """Var olan rezervasyon kaydını günceller."""
        if rezervasyon_id not in self.rezervasyonlar:
            return False
        self.rezervasyonlar[rezervasyon_id] = guncel_rez
        return True

    def rezervasyon_iptal(self, rezervasyon_id: int) -> bool:
        """Belirtilen rezervasyonun durumunu iptal olarak günceller."""
        mevcut = self.rezervasyonlar.get(rezervasyon_id)
        if mevcut is None:
            return False
        self.rezervasyonlar[rezervasyon_id] = replace(mevcut, durum="iptal")
        return True


def _baslangic_kayitlarini_yukle(depo: VeriDeposu) -> None:
    """Depoya varsayılan saha ve rezervasyon kayıtlarını ekler."""
    for ad, spor_turu, ucret, acilis, kapanis in BASLANGIC_SAHALARI:
        depo.saha_ekle(saha_olustur(ad, spor_turu, ucret, acilis, kapanis))
    for saha_id, musteri, tarih, baslangic, bitis in BASLANGIC_REZERVASYONLARI:
        saha = depo.sahalar[saha_id]
        depo.rezervasyon_ekle(
            rezervasyon_olustur(saha_id, saha, musteri, tarih, baslangic, bitis)
        )


def depo_olustur(baslangic_verisi: bool = True) -> VeriDeposu:
    """İsteğe bağlı başlangıç kayıtlarıyla yeni bir veri deposu oluşturur."""
    depo = VeriDeposu()
    if baslangic_verisi:
        _baslangic_kayitlarini_yukle(depo)
    return depo
