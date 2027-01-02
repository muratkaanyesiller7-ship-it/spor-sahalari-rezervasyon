"""Spor sahaları ve rezervasyonlar için SQLite kalıcı veritabanı katmanı."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass

from spor_rezervasyon.depo import BASLANGIC_REZERVASYONLARI, BASLANGIC_SAHALARI
from spor_rezervasyon.rezervasyon import Rezervasyon, rezervasyon_olustur
from spor_rezervasyon.saha import Saha, saha_olustur


def _satirdan_saha(satir: sqlite3.Row) -> tuple[int, Saha]:
    """SQLite satırını kimlik ve Saha nesnesine dönüştürür."""
    saha = Saha(
        ad=str(satir["ad"]),
        spor_turu=str(satir["spor_turu"]),
        saatlik_ucret=float(satir["saatlik_ucret"]),
        acilis_saati=int(satir["acilis_saati"]),
        kapanis_saati=int(satir["kapanis_saati"]),
        aktif=bool(satir["aktif"]),
    )
    return int(satir["id"]), saha


def _satirdan_rezervasyon(satir: sqlite3.Row) -> tuple[int, Rezervasyon]:
    """SQLite satırını kimlik ve Rezervasyon nesnesine dönüştürür."""
    rez = Rezervasyon(
        saha_id=int(satir["saha_id"]),
        musteri_adi=str(satir["musteri_adi"]),
        tarih=str(satir["tarih"]),
        baslangic_saati=int(satir["baslangic_saati"]),
        bitis_saati=int(satir["bitis_saati"]),
        toplam_ucret=float(satir["toplam_ucret"]),
        durum=str(satir["durum"]),
    )
    return int(satir["id"]), rez


def veritabani_baglan(db_yolu: str) -> sqlite3.Connection:
    """Belirtilen SQLite dosyasına Row destekli bağlantı açar."""
    baglanti = sqlite3.connect(db_yolu)
    baglanti.row_factory = sqlite3.Row
    baglanti.execute("PRAGMA foreign_keys = ON")
    return baglanti


@contextmanager
def _baglanti_yonet(db_yolu: str) -> Iterator[sqlite3.Connection]:
    """SQLite bağlantısını açar, işlem sonunda commit/rollback yapıp kapatır."""
    baglanti = veritabani_baglan(db_yolu)
    try:
        with baglanti:
            yield baglanti
    finally:
        baglanti.close()


def tablolari_olustur(db_yolu: str) -> None:
    """Sahalar ve rezervasyonlar tablolarını yoksa oluşturur."""
    with _baglanti_yonet(db_yolu) as baglanti:
        baglanti.execute(
            "CREATE TABLE IF NOT EXISTS sahalar ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "ad TEXT NOT NULL, "
            "spor_turu TEXT NOT NULL, "
            "saatlik_ucret REAL NOT NULL, "
            "acilis_saati INTEGER NOT NULL, "
            "kapanis_saati INTEGER NOT NULL, "
            "aktif INTEGER NOT NULL DEFAULT 1)"
        )
        baglanti.execute(
            "CREATE TABLE IF NOT EXISTS rezervasyonlar ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "saha_id INTEGER NOT NULL, "
            "musteri_adi TEXT NOT NULL, "
            "tarih TEXT NOT NULL, "
            "baslangic_saati INTEGER NOT NULL, "
            "bitis_saati INTEGER NOT NULL, "
            "toplam_ucret REAL NOT NULL, "
            "durum TEXT NOT NULL DEFAULT 'onayli', "
            "FOREIGN KEY (saha_id) REFERENCES sahalar(id))"
        )


def _saha_ekle_baglantida(baglanti: sqlite3.Connection, saha: Saha) -> int:
    """Verilen bağlantı üzerinden saha kaydı ekler ve kimliğini döner."""
    imlec = baglanti.execute(
        "INSERT INTO sahalar "
        "(ad, spor_turu, saatlik_ucret, acilis_saati, kapanis_saati, aktif) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (
            saha.ad,
            saha.spor_turu,
            saha.saatlik_ucret,
            saha.acilis_saati,
            saha.kapanis_saati,
            int(saha.aktif),
        ),
    )
    assert imlec.lastrowid is not None
    return int(imlec.lastrowid)


def _rezervasyon_ekle_baglantida(
    baglanti: sqlite3.Connection,
    rezervasyon: Rezervasyon,
) -> int:
    """Verilen bağlantı üzerinden rezervasyon kaydı ekler ve kimliğini döner."""
    imlec = baglanti.execute(
        "INSERT INTO rezervasyonlar "
        "(saha_id, musteri_adi, tarih, baslangic_saati, bitis_saati, "
        "toplam_ucret, durum) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            rezervasyon.saha_id,
            rezervasyon.musteri_adi,
            rezervasyon.tarih,
            rezervasyon.baslangic_saati,
            rezervasyon.bitis_saati,
            rezervasyon.toplam_ucret,
            rezervasyon.durum,
        ),
    )
    assert imlec.lastrowid is not None
    return int(imlec.lastrowid)


def baslangic_verilerini_yukle(db_yolu: str) -> None:
    """Tablo boşsa başlangıç saha ve rezervasyon kayıtlarını ekler."""
    with _baglanti_yonet(db_yolu) as baglanti:
        sayim = baglanti.execute("SELECT COUNT(*) FROM sahalar").fetchone()
        if int(sayim[0]) > 0:
            return
        saha_haritasi: dict[int, Saha] = {}
        for idx, (ad, spor, ucret, acilis, kapanis) in enumerate(
            BASLANGIC_SAHALARI, start=1
        ):
            saha = saha_olustur(ad, spor, ucret, acilis, kapanis)
            yeni_id = _saha_ekle_baglantida(baglanti, saha)
            saha_haritasi[idx] = saha
            assert yeni_id == idx
        for saha_id, musteri, tarih, baslangic, bitis in BASLANGIC_REZERVASYONLARI:
            rez = rezervasyon_olustur(
                saha_id, saha_haritasi[saha_id], musteri, tarih, baslangic, bitis
            )
            _rezervasyon_ekle_baglantida(baglanti, rez)


@dataclass
class SqliteDeposu:
    """Sahaları ve rezervasyonları SQLite dosyasında kalıcı olarak saklar."""

    db_yolu: str

    def saha_ekle(self, saha: Saha) -> int:
        """Yeni sahayı veritabanına kaydeder ve kimlik numarasını döndürür."""
        with _baglanti_yonet(self.db_yolu) as baglanti:
            return _saha_ekle_baglantida(baglanti, saha)

    def saha_getir(self, saha_id: int) -> Saha | None:
        """Kimlik numarasına göre sahayı bulur, yoksa None döndürür."""
        with _baglanti_yonet(self.db_yolu) as baglanti:
            satir = baglanti.execute(
                "SELECT * FROM sahalar WHERE id = ?", (saha_id,)
            ).fetchone()
        if satir is None:
            return None
        return _satirdan_saha(satir)[1]

    def sahalari_listele(self, spor_turu: str | None = None) -> list[tuple[int, Saha]]:
        """Tüm sahaları veya spor türüne göre filtrelenmiş sahaları döndürür."""
        with _baglanti_yonet(self.db_yolu) as baglanti:
            if spor_turu is None:
                satirlar = baglanti.execute(
                    "SELECT * FROM sahalar ORDER BY id"
                ).fetchall()
            else:
                aranan = spor_turu.strip().lower()
                satirlar = baglanti.execute(
                    "SELECT * FROM sahalar WHERE spor_turu = ? ORDER BY id",
                    (aranan,),
                ).fetchall()
        return [_satirdan_saha(satir) for satir in satirlar]

    def saha_guncelle(self, saha_id: int, guncel_saha: Saha) -> bool:
        """Var olan saha kaydını veritabanında günceller."""
        with _baglanti_yonet(self.db_yolu) as baglanti:
            imlec = baglanti.execute(
                "UPDATE sahalar SET ad = ?, spor_turu = ?, saatlik_ucret = ?, "
                "acilis_saati = ?, kapanis_saati = ?, aktif = ? WHERE id = ?",
                (
                    guncel_saha.ad,
                    guncel_saha.spor_turu,
                    guncel_saha.saatlik_ucret,
                    guncel_saha.acilis_saati,
                    guncel_saha.kapanis_saati,
                    int(guncel_saha.aktif),
                    saha_id,
                ),
            )
            return imlec.rowcount > 0

    def saha_sil(self, saha_id: int) -> bool:
        """İptal edilmiş rezervasyonları temizleyip sahayı veritabanından siler."""
        with _baglanti_yonet(self.db_yolu) as baglanti:
            baglanti.execute(
                "DELETE FROM rezervasyonlar WHERE saha_id = ? AND durum = 'iptal'",
                (saha_id,),
            )
            imlec = baglanti.execute("DELETE FROM sahalar WHERE id = ?", (saha_id,))
            return imlec.rowcount > 0

    def rezervasyon_ekle(self, rezervasyon: Rezervasyon) -> int:
        """Yeni rezervasyonu veritabanına kaydeder ve kimliğini döndürür."""
        with _baglanti_yonet(self.db_yolu) as baglanti:
            return _rezervasyon_ekle_baglantida(baglanti, rezervasyon)

    def rezervasyon_getir(self, rezervasyon_id: int) -> Rezervasyon | None:
        """Kimlik numarasına göre rezervasyonu bulur, yoksa None döndürür."""
        with _baglanti_yonet(self.db_yolu) as baglanti:
            satir = baglanti.execute(
                "SELECT * FROM rezervasyonlar WHERE id = ?", (rezervasyon_id,)
            ).fetchone()
        if satir is None:
            return None
        return _satirdan_rezervasyon(satir)[1]

    def rezervasyonlari_listele(
        self,
        saha_id: int | None = None,
        tarih: str | None = None,
    ) -> list[tuple[int, Rezervasyon]]:
        """Rezervasyonları isteğe bağlı saha veya tarih filtresiyle döndürür."""
        kosullar, parametreler = _rezervasyon_filtre_sql(saha_id, tarih)
        sorgu = f"SELECT * FROM rezervasyonlar {kosullar} ORDER BY id"
        with _baglanti_yonet(self.db_yolu) as baglanti:
            satirlar = baglanti.execute(sorgu, parametreler).fetchall()
        return [_satirdan_rezervasyon(satir) for satir in satirlar]

    def rezervasyon_guncelle(
        self,
        rezervasyon_id: int,
        guncel_rez: Rezervasyon,
    ) -> bool:
        """Var olan rezervasyon kaydını veritabanında günceller."""
        with _baglanti_yonet(self.db_yolu) as baglanti:
            imlec = baglanti.execute(
                "UPDATE rezervasyonlar SET saha_id = ?, musteri_adi = ?, tarih = ?, "
                "baslangic_saati = ?, bitis_saati = ?, toplam_ucret = ?, durum = ? "
                "WHERE id = ?",
                (
                    guncel_rez.saha_id,
                    guncel_rez.musteri_adi,
                    guncel_rez.tarih,
                    guncel_rez.baslangic_saati,
                    guncel_rez.bitis_saati,
                    guncel_rez.toplam_ucret,
                    guncel_rez.durum,
                    rezervasyon_id,
                ),
            )
            return imlec.rowcount > 0

    def rezervasyon_iptal(self, rezervasyon_id: int) -> bool:
        """Belirtilen rezervasyonu veritabanında iptal durumuna alır."""
        with _baglanti_yonet(self.db_yolu) as baglanti:
            imlec = baglanti.execute(
                "UPDATE rezervasyonlar SET durum = 'iptal' WHERE id = ?",
                (rezervasyon_id,),
            )
            return imlec.rowcount > 0


def _rezervasyon_filtre_sql(
    saha_id: int | None,
    tarih: str | None,
) -> tuple[str, list[object]]:
    """Rezervasyon listeleme sorgusu için parametreli WHERE koşulu kurar."""
    parcalar: list[str] = []
    parametreler: list[object] = []
    if saha_id is not None:
        parcalar.append("saha_id = ?")
        parametreler.append(saha_id)
    if tarih is not None:
        parcalar.append("tarih = ?")
        parametreler.append(tarih.strip())
    if not parcalar:
        return "", parametreler
    return "WHERE " + " AND ".join(parcalar), parametreler


def sqlite_depo_olustur(db_yolu: str, baslangic_verisi: bool = True) -> SqliteDeposu:
    """Tabloları hazırlayıp kullanıma hazır SqliteDeposu örneği döndürür."""
    tablolari_olustur(db_yolu)
    if baslangic_verisi:
        baslangic_verilerini_yukle(db_yolu)
    return SqliteDeposu(db_yolu=db_yolu)
