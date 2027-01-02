"""Spor sahaları için Flask JSON API uç noktaları."""

from collections.abc import Mapping

from flask import Blueprint, redirect, render_template, request, url_for
from flask.typing import ResponseReturnValue

from spor_rezervasyon.api_yardimcilari import (
    DepoTipi,
    depoyu_al,
    json_nesnesi_al,
    tam_sayi_al,
    zorunlu_metin_al,
)
from spor_rezervasyon.rezervasyon import rezervasyon_sozluge_cevir
from spor_rezervasyon.saha import (
    GECERLI_SPOR_TURLERI,
    Saha,
    saha_olustur,
    saha_sozluge_cevir,
)

saha_bp = Blueprint("saha_api", __name__)


def _sayi_al(veri: dict[str, object], alan: str) -> float:
    """Belirtilen alanın sayı tipinde olduğunu doğrular."""
    deger = veri.get(alan)
    if isinstance(deger, bool) or not isinstance(deger, (int, float)):
        raise ValueError(f"{alan} alanı geçerli bir sayı olmalıdır.")
    return float(deger)


def _aktif_durumu_al(veri: dict[str, object]) -> bool:
    """İsteğe bağlı aktif alanının mantıksal değer olduğunu doğrular."""
    deger = veri.get("aktif", True)
    if not isinstance(deger, bool):
        raise ValueError("aktif alanı mantıksal değer olmalıdır.")
    return deger


def _saha_olustur_istekten(veri: dict[str, object]) -> Saha:
    """İstek sözlüğünden alanları doğrulayıp Saha nesnesi üretir."""
    return saha_olustur(
        ad=zorunlu_metin_al(veri, "ad"),
        spor_turu=zorunlu_metin_al(veri, "spor_turu"),
        saatlik_ucret=_sayi_al(veri, "saatlik_ucret"),
        acilis_saati=tam_sayi_al(veri, "acilis_saati", 8),
        kapanis_saati=tam_sayi_al(veri, "kapanis_saati", 23),
        aktif=_aktif_durumu_al(veri),
    )


def _aktif_sorgusu_al() -> bool | None:
    """İsteğe bağlı aktif sorgu parametresini mantıksal değere çevirir."""
    ham_aktif = request.args.get("aktif")
    if ham_aktif is None:
        return None
    temiz = ham_aktif.strip().lower()
    if temiz == "true":
        return True
    if temiz == "false":
        return False
    raise ValueError("aktif sorgu parametresi true veya false olmalıdır.")


@saha_bp.get("/sahalar")
def saha_listesi_api() -> ResponseReturnValue:
    """Tüm sahaları veya spor türü/aktiflik filtresine göre sahaları listeler."""
    try:
        aktif_filtre = _aktif_sorgusu_al()
    except ValueError as hata:
        return {"hata": str(hata)}, 400
    spor_turu = request.args.get("spor_turu")
    kayitlar = depoyu_al().sahalari_listele(spor_turu=spor_turu)
    sonuc = [
        saha_sozluge_cevir(saha, saha_id)
        for saha_id, saha in kayitlar
        if aktif_filtre is None or saha.aktif is aktif_filtre
    ]
    return sonuc, 200


@saha_bp.get("/sahalar/<int:saha_id>")
def saha_getir_api(saha_id: int) -> ResponseReturnValue:
    """Kimlik numarasına göre tek bir sahayı döndürür."""
    saha = depoyu_al().saha_getir(saha_id)
    if saha is None:
        return {"hata": "Saha bulunamadı."}, 404
    return saha_sozluge_cevir(saha, saha_id), 200


@saha_bp.post("/sahalar")
def saha_ekle_api() -> ResponseReturnValue:
    """JSON isteğiyle yeni bir spor sahası oluşturur."""
    veri = json_nesnesi_al()
    if veri is None:
        return {"hata": "Geçerli bir JSON nesnesi gönderilmelidir."}, 400
    try:
        yeni_saha = _saha_olustur_istekten(veri)
    except ValueError as hata:
        return {"hata": str(hata)}, 400
    yeni_id = depoyu_al().saha_ekle(yeni_saha)
    return saha_sozluge_cevir(yeni_saha, yeni_id), 201


def _formdan_tam_sayi(deger: str, alan: str) -> int:
    """Form metnini tam sayıya çevirir."""
    try:
        return int(deger.strip())
    except ValueError as hata:
        raise ValueError(f"{alan} tam sayı olmalıdır.") from hata


def _formdan_sayi(deger: str, alan: str) -> float:
    """Form metnini ondalıklı sayıya çevirir."""
    try:
        return float(deger.strip())
    except ValueError as hata:
        raise ValueError(f"{alan} sayı olmalıdır.") from hata


def _saha_formundan_olustur(form: Mapping[str, str]) -> Saha:
    """HTML form alanlarından Saha nesnesi oluşturur."""
    return saha_olustur(
        ad=form.get("ad", ""),
        spor_turu=form.get("spor_turu", ""),
        saatlik_ucret=_formdan_sayi(form.get("saatlik_ucret", ""), "saatlik_ucret"),
        acilis_saati=_formdan_tam_sayi(form.get("acilis_saati", "8"), "acilis_saati"),
        kapanis_saati=_formdan_tam_sayi(
            form.get("kapanis_saati", "23"), "kapanis_saati"
        ),
    )


@saha_bp.put("/sahalar/<int:saha_id>")
def saha_guncelle_api(saha_id: int) -> ResponseReturnValue:
    """Var olan bir sahayı JSON isteğiyle günceller."""
    depo = depoyu_al()
    if depo.saha_getir(saha_id) is None:
        return {"hata": "Saha bulunamadı."}, 404
    veri = json_nesnesi_al()
    if veri is None:
        return {"hata": "Geçerli bir JSON nesnesi gönderilmelidir."}, 400
    try:
        guncel_saha = _saha_olustur_istekten(veri)
    except ValueError as hata:
        return {"hata": str(hata)}, 400
    depo.saha_guncelle(saha_id, guncel_saha)
    return saha_sozluge_cevir(guncel_saha, saha_id), 200


@saha_bp.delete("/sahalar/<int:saha_id>")
def saha_sil_api(saha_id: int) -> ResponseReturnValue:
    """Aktif rezervasyonu olmayan sahayı siler."""
    depo = depoyu_al()
    if depo.saha_getir(saha_id) is None:
        return {"hata": "Saha bulunamadı."}, 404
    aktif_rezler = [
        rez
        for _, rez in depo.rezervasyonlari_listele(saha_id=saha_id)
        if rez.durum != "iptal"
    ]
    if aktif_rezler:
        return {"hata": "Aktif rezervasyonu olan saha silinemez."}, 409
    depo.saha_sil(saha_id)
    return {"silindi": saha_id}, 200


@saha_bp.get("/web")
def web_ana_sayfa() -> ResponseReturnValue:
    """Spor sahalarını isteğe bağlı spor türü filtresiyle HTML sayfasında listeler."""
    spor_turu = request.args.get("spor_turu")
    secili_tur = spor_turu.strip().lower() if spor_turu else None
    kayitlar = depoyu_al().sahalari_listele(spor_turu=secili_tur)
    sahalar = [saha_sozluge_cevir(saha, saha_id) for saha_id, saha in kayitlar]
    return (
        render_template(
            "sahalar.html",
            sahalar=sahalar,
            spor_turleri=GECERLI_SPOR_TURLERI,
            secili_tur=secili_tur,
        ),
        200,
    )


@saha_bp.get("/web/sahalar/yeni")
def web_yeni_saha_formu() -> ResponseReturnValue:
    """Yeni saha ekleme HTML formunu gösterir."""
    return (
        render_template(
            "yeni_saha.html", form={"acilis_saati": "8", "kapanis_saati": "23"}
        ),
        200,
    )


@saha_bp.post("/web/sahalar/yeni")
def web_yeni_saha_kaydet() -> ResponseReturnValue:
    """HTML formundan gelen yeni sahayı doğrular ve kaydeder."""
    try:
        yeni_saha = _saha_formundan_olustur(request.form)
    except ValueError as hata:
        return (
            render_template("yeni_saha.html", hata=str(hata), form=request.form),
            400,
        )
    yeni_id = depoyu_al().saha_ekle(yeni_saha)
    return redirect(url_for("saha_api.web_saha_detay", saha_id=yeni_id))


def _saha_rezervasyonlari(depo: DepoTipi, saha_id: int) -> list[dict[str, object]]:
    """Belirtilen sahaya ait rezervasyonları sözlük listesi olarak döndürür."""
    return [
        rezervasyon_sozluge_cevir(rez, rid)
        for rid, rez in depo.rezervasyonlari_listele(saha_id=saha_id)
    ]


@saha_bp.get("/web/sahalar/<int:saha_id>")
def web_saha_detay(saha_id: int) -> ResponseReturnValue:
    """Tek bir spor sahasının detay HTML sayfasını döndürür."""
    depo = depoyu_al()
    saha = depo.saha_getir(saha_id)
    if saha is None:
        return render_template("bulunamadi.html"), 404
    return (
        render_template(
            "saha_detay.html",
            saha=saha_sozluge_cevir(saha, saha_id),
            rezervasyonlar=_saha_rezervasyonlari(depo, saha_id),
        ),
        200,
    )


@saha_bp.post("/web/sahalar/<int:saha_id>/sil")
def web_saha_sil(saha_id: int) -> ResponseReturnValue:
    """Tarayıcı formundan gelen saha silme isteğini işler."""
    depo = depoyu_al()
    saha = depo.saha_getir(saha_id)
    if saha is None:
        return render_template("bulunamadi.html"), 404
    aktif_rezler = [
        rez
        for _, rez in depo.rezervasyonlari_listele(saha_id=saha_id)
        if rez.durum != "iptal"
    ]
    if aktif_rezler:
        return (
            render_template(
                "saha_detay.html",
                saha=saha_sozluge_cevir(saha, saha_id),
                rezervasyonlar=_saha_rezervasyonlari(depo, saha_id),
                hata="Aktif rezervasyonu olan saha silinemez.",
            ),
            409,
        )
    depo.saha_sil(saha_id)
    return redirect(url_for("saha_api.web_ana_sayfa"))
