"""Spor sahaları için Flask JSON API uç noktaları."""

from flask import Blueprint, redirect, render_template, request, url_for
from flask.typing import ResponseReturnValue

from spor_rezervasyon.api_yardimcilari import (
    depoyu_al,
    json_nesnesi_al,
    tam_sayi_al,
    zorunlu_metin_al,
)
from spor_rezervasyon.saha import Saha, saha_olustur, saha_sozluge_cevir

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


@saha_bp.put("/sahalar/<int:saha_id>")
def saha_guncelle_api(saha_id: int) -> ResponseReturnValue:
    """JSON isteğiyle mevcut bir spor sahasını günceller."""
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
    """Belirtilen kimlikteki spor sahasını siler."""
    if not depoyu_al().saha_sil(saha_id):
        return {"hata": "Saha bulunamadı."}, 404
    return {"mesaj": "Saha silindi."}, 200


def _form_sayisi_al(deger: str, alan_adi: str) -> float:
    """Formdan gelen metin değeri ondalıklı sayıya çevirir."""
    try:
        return float(deger)
    except ValueError as hata:
        raise ValueError(f"{alan_adi} geçerli bir sayı olmalıdır.") from hata


def _form_tam_sayisi_al(deger: str, alan_adi: str) -> int:
    """Formdan gelen metin değeri tam sayıya çevirir."""
    try:
        return int(deger)
    except ValueError as hata:
        raise ValueError(f"{alan_adi} tam sayı olmalıdır.") from hata


def _formdan_saha_olustur(form_veri: dict[str, str]) -> Saha:
    """Form alanlarını doğrulayarak yeni bir Saha nesnesi üretir."""
    return saha_olustur(
        ad=form_veri["ad"],
        spor_turu=form_veri["spor_turu"],
        saatlik_ucret=_form_sayisi_al(form_veri["saatlik_ucret"], "Saatlik ücret"),
        acilis_saati=_form_tam_sayisi_al(form_veri["acilis_saati"], "Açılış saati"),
        kapanis_saati=_form_tam_sayisi_al(form_veri["kapanis_saati"], "Kapanış saati"),
    )


def _saha_form_girdileri() -> dict[str, str]:
    """İstek formundan saha alanlarını temizleyerek sözlük olarak alır."""
    return {
        "ad": request.form.get("ad", "").strip(),
        "spor_turu": request.form.get("spor_turu", "").strip(),
        "saatlik_ucret": request.form.get("saatlik_ucret", "").strip(),
        "acilis_saati": request.form.get("acilis_saati", "8").strip() or "8",
        "kapanis_saati": request.form.get("kapanis_saati", "23").strip() or "23",
    }


@saha_bp.get("/web")
def web_ana_sayfa() -> ResponseReturnValue:
    """Spor sahalarını tarayıcı için HTML sayfasında listeler."""
    kayitlar = depoyu_al().sahalari_listele()
    sahalar = [saha_sozluge_cevir(saha, saha_id) for saha_id, saha in kayitlar]
    return render_template("sahalar.html", sahalar=sahalar), 200


@saha_bp.get("/web/sahalar/yeni")
def web_yeni_saha_formu() -> ResponseReturnValue:
    """Yeni spor sahası eklemek için HTML form sayfasını döndürür."""
    return render_template(
        "saha_yeni.html",
        ad="",
        spor_turu="",
        saatlik_ucret="",
        acilis_saati="8",
        kapanis_saati="23",
    ), 200


@saha_bp.post("/web/sahalar/yeni")
def web_yeni_saha_kaydet() -> ResponseReturnValue:
    """Form verisiyle yeni saha oluşturur ve detay sayfasına yönlendirir."""
    girdiler = _saha_form_girdileri()
    try:
        yeni_saha = _formdan_saha_olustur(girdiler)
    except ValueError as hata:
        return render_template("saha_yeni.html", hata=str(hata), **girdiler), 400
    yeni_id = depoyu_al().saha_ekle(yeni_saha)
    return redirect(url_for("saha_api.web_saha_detay", saha_id=yeni_id))


@saha_bp.get("/web/sahalar/<int:saha_id>")
def web_saha_detay(saha_id: int) -> ResponseReturnValue:
    """Tek bir spor sahasının detay HTML sayfasını döndürür."""
    saha = depoyu_al().saha_getir(saha_id)
    if saha is None:
        return render_template("bulunamadi.html"), 404
    return (
        render_template("saha_detay.html", saha=saha_sozluge_cevir(saha, saha_id)),
        200,
    )


@saha_bp.post("/web/sahalar/<int:saha_id>/sil")
def web_saha_sil(saha_id: int) -> ResponseReturnValue:
    """Saha detay sayfasındaki silme formunu işleyip listeye yönlendirir."""
    if not depoyu_al().saha_sil(saha_id):
        return render_template("bulunamadi.html"), 404
    return redirect(url_for("saha_api.web_ana_sayfa"))
