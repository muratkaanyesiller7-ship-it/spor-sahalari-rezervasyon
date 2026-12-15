"""Spor sahaları için Flask JSON API uç noktaları."""

from typing import cast

from flask import Blueprint, current_app, request
from flask.typing import ResponseReturnValue

from spor_rezervasyon.depo import VeriDeposu
from spor_rezervasyon.saha import Saha, saha_olustur, saha_sozluge_cevir

saha_bp = Blueprint("saha_api", __name__)


def _depoyu_al() -> VeriDeposu:
    """Aktif Flask uygulamasına bağlı veri deposunu döndürür."""
    return cast(VeriDeposu, current_app.extensions["depo"])


def _json_nesnesi_al() -> dict[str, object] | None:
    """İstek gövdesindeki JSON nesnesini sözlük olarak okur."""
    ham: object = request.get_json(silent=True)
    if not isinstance(ham, dict):
        return None
    return ham


def _zorunlu_metin_al(veri: dict[str, object], alan: str) -> str:
    """Belirtilen alanın metin tipinde olduğunu doğrular."""
    deger = veri.get(alan)
    if not isinstance(deger, str):
        raise ValueError(f"{alan} alanı metin olmalıdır.")
    return deger


def _sayi_al(veri: dict[str, object], alan: str) -> float:
    """Belirtilen alanın sayı tipinde olduğunu doğrular."""
    deger = veri.get(alan)
    if isinstance(deger, bool) or not isinstance(deger, (int, float)):
        raise ValueError(f"{alan} alanı geçerli bir sayı olmalıdır.")
    return float(deger)


def _tam_sayi_al(veri: dict[str, object], alan: str, varsayilan: int) -> int:
    """İsteğe bağlı tam sayı alanını doğrular veya varsayılanı döndürür."""
    deger = veri.get(alan, varsayilan)
    if isinstance(deger, bool) or not isinstance(deger, int):
        raise ValueError(f"{alan} alanı tam sayı olmalıdır.")
    return deger


def _aktif_durumu_al(veri: dict[str, object]) -> bool:
    """İsteğe bağlı aktif alanının mantıksal değer olduğunu doğrular."""
    deger = veri.get("aktif", True)
    if not isinstance(deger, bool):
        raise ValueError("aktif alanı mantıksal değer olmalıdır.")
    return deger


def _saha_olustur_istekten(veri: dict[str, object]) -> Saha:
    """İstek sözlüğünden alanları doğrulayıp Saha nesnesi üretir."""
    return saha_olustur(
        ad=_zorunlu_metin_al(veri, "ad"),
        spor_turu=_zorunlu_metin_al(veri, "spor_turu"),
        saatlik_ucret=_sayi_al(veri, "saatlik_ucret"),
        acilis_saati=_tam_sayi_al(veri, "acilis_saati", 8),
        kapanis_saati=_tam_sayi_al(veri, "kapanis_saati", 23),
        aktif=_aktif_durumu_al(veri),
    )


@saha_bp.get("/sahalar")
def saha_listesi_api() -> ResponseReturnValue:
    """Tüm sahaları veya spor türüne göre filtrelenmiş sahaları listeler."""
    spor_turu = request.args.get("spor_turu")
    kayitlar = _depoyu_al().sahalari_listele(spor_turu=spor_turu)
    sonuc = [saha_sozluge_cevir(saha, saha_id) for saha_id, saha in kayitlar]
    return sonuc, 200


@saha_bp.get("/sahalar/<int:saha_id>")
def saha_getir_api(saha_id: int) -> ResponseReturnValue:
    """Kimlik numarasına göre tek bir sahayı döndürür."""
    saha = _depoyu_al().saha_getir(saha_id)
    if saha is None:
        return {"hata": "Saha bulunamadı."}, 404
    return saha_sozluge_cevir(saha, saha_id), 200


@saha_bp.post("/sahalar")
def saha_ekle_api() -> ResponseReturnValue:
    """JSON isteğiyle yeni bir spor sahası oluşturur."""
    veri = _json_nesnesi_al()
    if veri is None:
        return {"hata": "Geçerli bir JSON nesnesi gönderilmelidir."}, 400
    try:
        yeni_saha = _saha_olustur_istekten(veri)
    except ValueError as hata:
        return {"hata": str(hata)}, 400
    yeni_id = _depoyu_al().saha_ekle(yeni_saha)
    return saha_sozluge_cevir(yeni_saha, yeni_id), 201
