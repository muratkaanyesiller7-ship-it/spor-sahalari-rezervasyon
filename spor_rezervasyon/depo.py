"""Uygulama içi bellek tabanlı veri deposu."""

from dataclasses import dataclass, field

from spor_rezervasyon.saha import Saha, saha_olustur

BASLANGIC_SAHALARI: tuple[tuple[str, str, float, int, int], ...] = (
    ("Merkez Halı Saha", "futbol", 800.0, 8, 23),
    ("Olimpik Basketbol Salonu", "basketbol", 650.0, 9, 22),
    ("Açık Tenis Kortu", "tenis", 450.0, 7, 21),
)


@dataclass
class VeriDeposu:
    """Sahaları bellek üzerinde kimlik numarasıyla saklar."""

    sahalar: dict[int, Saha] = field(default_factory=dict)
    sonraki_saha_id: int = 1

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


def depo_olustur(baslangic_verisi: bool = True) -> VeriDeposu:
    """İsteğe bağlı başlangıç kayıtlarıyla yeni bir veri deposu oluşturur."""
    depo = VeriDeposu()
    if baslangic_verisi:
        for ad, spor_turu, ucret, acilis, kapanis in BASLANGIC_SAHALARI:
            depo.saha_ekle(saha_olustur(ad, spor_turu, ucret, acilis, kapanis))
    return depo
