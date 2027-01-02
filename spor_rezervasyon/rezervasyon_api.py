"""Rezervasyonlar için Flask JSON API uç noktaları."""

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
from spor_rezervasyon.rezervasyon import (
    Rezervasyon,
    rezervasyon_olustur,
    rezervasyon_sozluge_cevir,
    tarihi_dogrula,
)
from spor_rezervasyon.saha import Saha

rezervasyon_bp = Blueprint("rezervasyon_api", __name__)


def _saha_id_sorgusu_al() -> int | None:
    """İsteğe bağlı saha_id sorgu parametresini pozitif tam sayı olarak çözer."""
    ham_saha_id = request.args.get("saha_id")
    if ham_saha_id is None:
        return None
    try:
        saha_id = int(ham_saha_id)
    except ValueError as hata:
        raise ValueError("saha_id sorgu parametresi tam sayı olmalıdır.") from hata
    if saha_id <= 0:
        raise ValueError("saha_id sorgu parametresi pozitif olmalıdır.")
    return saha_id


def _tarih_sorgusu_al() -> str | None:
    """İsteğe bağlı tarih sorgu parametresini YYYY-AA-GG olarak doğrular."""
    ham_tarih = request.args.get("tarih")
    if ham_tarih is None:
        return None
    return tarihi_dogrula(ham_tarih)


def _musteri_uygun_mu(rez: Rezervasyon, aranan: str | None) -> bool:
    """Rezervasyonun müşteri adı aramasıyla eşleşip eşleşmediğini döndürür."""
    if aranan is None:
        return True
    return aranan.strip().lower() in rez.musteri_adi.lower()


def _istekten_rezervasyon_uret(
    depo: DepoTipi,
    veri: dict[str, object],
    saha_id: int,
    saha: Saha,
    haric_id: int | None = None,
) -> Rezervasyon:
    """İstek sözlüğünden alanları okuyup iş kurallarıyla rezervasyon oluşturur."""
    mevcutlar = [
        rez
        for rid, rez in depo.rezervasyonlari_listele(saha_id=saha_id)
        if rid != haric_id
    ]
    return rezervasyon_olustur(
        saha_id=saha_id,
        saha=saha,
        musteri_adi=zorunlu_metin_al(veri, "musteri_adi"),
        tarih=zorunlu_metin_al(veri, "tarih"),
        baslangic_saati=tam_sayi_al(veri, "baslangic_saati"),
        bitis_saati=tam_sayi_al(veri, "bitis_saati"),
        mevcutlar=mevcutlar,
    )


def _istekten_guncelle_veya_ekle(
    depo: DepoTipi,
    haric_id: int | None = None,
) -> tuple[Rezervasyon | None, ResponseReturnValue | None]:
    """JSON isteğinden rezervasyon üretir veya uygun HTTP hata yanıtı döndürür."""
    veri = json_nesnesi_al()
    if veri is None:
        return None, ({"hata": "Geçerli bir JSON nesnesi gönderilmelidir."}, 400)
    try:
        saha_id = tam_sayi_al(veri, "saha_id")
    except ValueError as hata:
        return None, ({"hata": str(hata)}, 400)
    saha = depo.saha_getir(saha_id)
    if saha is None:
        return None, ({"hata": "Belirtilen saha bulunamadı."}, 404)
    try:
        rez = _istekten_rezervasyon_uret(depo, veri, saha_id, saha, haric_id)
    except ValueError as hata:
        mesaj = str(hata)
        return None, ({"hata": mesaj}, _hata_durum_kodu(mesaj))
    return rez, None


def _form_tam_sayi(deger: str, alan: str) -> int:
    """Form alanını tam sayıya çevirir."""
    try:
        return int(deger.strip())
    except ValueError as hata:
        raise ValueError(f"{alan} tam sayı olmalıdır.") from hata


def _formdan_rezervasyon_olustur(
    depo: DepoTipi,
    form: Mapping[str, str],
) -> Rezervasyon:
    """HTML form alanlarından rezervasyon oluşturur."""
    saha_id = _form_tam_sayi(form.get("saha_id", ""), "saha_id")
    saha = depo.saha_getir(saha_id)
    if saha is None:
        raise LookupError("Belirtilen saha bulunamadı.")
    mevcutlar = [rez for _, rez in depo.rezervasyonlari_listele(saha_id=saha_id)]
    return rezervasyon_olustur(
        saha_id=saha_id,
        saha=saha,
        musteri_adi=form.get("musteri_adi", ""),
        tarih=form.get("tarih", ""),
        baslangic_saati=_form_tam_sayi(form.get("baslangic_saati", ""), "baslangic"),
        bitis_saati=_form_tam_sayi(form.get("bitis_saati", ""), "bitis"),
        mevcutlar=mevcutlar,
    )


def _hata_durum_kodu(mesaj: str) -> int:
    """Hata mesajına göre uygun HTTP durum kodunu (409 veya 400) döndürür."""
    if "başka bir rezervasyon var" in mesaj:
        return 409
    return 400


@rezervasyon_bp.get("/rezervasyonlar")
def rezervasyon_listesi_api() -> ResponseReturnValue:
    """Tüm rezervasyonları veya filtrelenmiş rezervasyonları listeler."""
    try:
        saha_id = _saha_id_sorgusu_al()
        tarih = _tarih_sorgusu_al()
    except ValueError as hata:
        return {"hata": str(hata)}, 400
    musteri = request.args.get("musteri")
    kayitlar = depoyu_al().rezervasyonlari_listele(saha_id=saha_id, tarih=tarih)
    sonuc = [
        rezervasyon_sozluge_cevir(rez, rid)
        for rid, rez in kayitlar
        if _musteri_uygun_mu(rez, musteri)
    ]
    return sonuc, 200


@rezervasyon_bp.get("/rezervasyonlar/<int:rezervasyon_id>")
def rezervasyon_getir_api(rezervasyon_id: int) -> ResponseReturnValue:
    """Kimlik numarasına göre tek bir rezervasyonu döndürür."""
    rez = depoyu_al().rezervasyon_getir(rezervasyon_id)
    if rez is None:
        return {"hata": "Rezervasyon bulunamadı."}, 404
    return rezervasyon_sozluge_cevir(rez, rezervasyon_id), 200


@rezervasyon_bp.post("/rezervasyonlar")
def rezervasyon_ekle_api() -> ResponseReturnValue:
    """JSON isteğiyle yeni bir rezervasyon oluşturur."""
    depo = depoyu_al()
    yeni_rez, hata_yaniti = _istekten_guncelle_veya_ekle(depo)
    if hata_yaniti is not None:
        return hata_yaniti
    assert yeni_rez is not None
    yeni_id = depo.rezervasyon_ekle(yeni_rez)
    return rezervasyon_sozluge_cevir(yeni_rez, yeni_id), 201


@rezervasyon_bp.put("/rezervasyonlar/<int:rezervasyon_id>")
def rezervasyon_guncelle_api(rezervasyon_id: int) -> ResponseReturnValue:
    """Var olan bir rezervasyonu çakışma kontrolüyle günceller."""
    depo = depoyu_al()
    if depo.rezervasyon_getir(rezervasyon_id) is None:
        return {"hata": "Rezervasyon bulunamadı."}, 404
    guncel_rez, hata_yaniti = _istekten_guncelle_veya_ekle(
        depo, haric_id=rezervasyon_id
    )
    if hata_yaniti is not None:
        return hata_yaniti
    assert guncel_rez is not None
    depo.rezervasyon_guncelle(rezervasyon_id, guncel_rez)
    return rezervasyon_sozluge_cevir(guncel_rez, rezervasyon_id), 200


@rezervasyon_bp.delete("/rezervasyonlar/<int:rezervasyon_id>")
def rezervasyon_iptal_api(rezervasyon_id: int) -> ResponseReturnValue:
    """Belirtilen rezervasyonu iptal durumuna alır."""
    depo = depoyu_al()
    if not depo.rezervasyon_iptal(rezervasyon_id):
        return {"hata": "Rezervasyon bulunamadı."}, 404
    return {"iptal_edildi": rezervasyon_id, "durum": "iptal"}, 200


def _web_tarih_filtresi_al() -> tuple[str | None, str | None]:
    """Web rezervasyon listesinde isteğe bağlı tarih filtresini doğrular."""
    ham = request.args.get("tarih", "").strip()
    if not ham:
        return None, None
    try:
        return tarihi_dogrula(ham), None
    except ValueError as hata:
        return None, str(hata)


@rezervasyon_bp.get("/web/rezervasyonlar")
def web_rezervasyonlar_sayfasi() -> ResponseReturnValue:
    """Rezervasyonları tarayıcı için HTML sayfasında listeler."""
    depo = depoyu_al()
    saha_adlari = {sid: saha.ad for sid, saha in depo.sahalari_listele()}
    tarih, hata = _web_tarih_filtresi_al()
    musteri = request.args.get("musteri")
    kayitlar = depo.rezervasyonlari_listele(tarih=tarih)
    rezler = [
        rezervasyon_sozluge_cevir(rez, rid)
        for rid, rez in kayitlar
        if _musteri_uygun_mu(rez, musteri)
    ]
    durum_kodu = 400 if hata is not None else 200
    return (
        render_template(
            "rezervasyonlar.html",
            rezervasyonlar=rezler,
            saha_adlari=saha_adlari,
            hata=hata,
            tarih=request.args.get("tarih", ""),
            musteri=musteri or "",
        ),
        durum_kodu,
    )


@rezervasyon_bp.post("/web/rezervasyonlar/<int:rezervasyon_id>/iptal")
def web_rezervasyon_iptal(rezervasyon_id: int) -> ResponseReturnValue:
    """Tarayıcı formundan gelen rezervasyon iptal isteğini işler."""
    if not depoyu_al().rezervasyon_iptal(rezervasyon_id):
        return (
            render_template(
                "bulunamadi.html",
                hata_baslik="Rezervasyon bulunamadı",
                hata_mesaj="Aradığınız rezervasyon Aganigi sisteminde kayıtlı değil.",
            ),
            404,
        )
    return redirect(url_for("rezervasyon_api.web_rezervasyonlar_sayfasi"))


@rezervasyon_bp.get("/web/rezervasyonlar/yeni")
def web_yeni_rezervasyon_formu() -> ResponseReturnValue:
    """Yeni rezervasyon oluşturma HTML formunu gösterir."""
    sahalar = depoyu_al().sahalari_listele()
    return render_template("yeni_rezervasyon.html", sahalar=sahalar, form={}), 200


@rezervasyon_bp.post("/web/rezervasyonlar/yeni")
def web_yeni_rezervasyon_kaydet() -> ResponseReturnValue:
    """HTML formundan gelen rezervasyonu doğrular ve kaydeder."""
    depo = depoyu_al()
    sahalar = depo.sahalari_listele()
    try:
        yeni_rez = _formdan_rezervasyon_olustur(depo, request.form)
    except LookupError as hata:
        return (
            render_template(
                "yeni_rezervasyon.html",
                sahalar=sahalar,
                hata=str(hata),
                form=request.form,
            ),
            404,
        )
    except ValueError as hata:
        mesaj = str(hata)
        return (
            render_template(
                "yeni_rezervasyon.html",
                sahalar=sahalar,
                hata=mesaj,
                form=request.form,
            ),
            _hata_durum_kodu(mesaj),
        )
    depo.rezervasyon_ekle(yeni_rez)
    return redirect(url_for("rezervasyon_api.web_rezervasyonlar_sayfasi"))
