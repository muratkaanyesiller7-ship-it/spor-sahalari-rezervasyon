"""Rezervasyonlar için Flask JSON API uç noktaları."""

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
from spor_rezervasyon.saha import Saha, saha_sozluge_cevir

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
    haric_rezervasyon_id: int | None = None,
) -> Rezervasyon:
    """İstek sözlüğünden alanları okuyup iş kurallarıyla rezervasyon oluşturur."""
    mevcutlar = [
        rez
        for rid, rez in depo.rezervasyonlari_listele(saha_id=saha_id)
        if rid != haric_rezervasyon_id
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


def _rezervasyon_istek_dogrula(
    depo: DepoTipi,
    haric_rezervasyon_id: int | None = None,
) -> tuple[Rezervasyon, None] | tuple[None, tuple[dict[str, str], int]]:
    """JSON rezervasyon isteğini doğrular; başarılıysa Rezervasyon döndürür."""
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
        rez = _istekten_rezervasyon_uret(
            depo, veri, saha_id, saha, haric_rezervasyon_id
        )
    except ValueError as hata:
        mesaj = str(hata)
        return None, ({"hata": mesaj}, _hata_durum_kodu(mesaj))
    return rez, None


@rezervasyon_bp.post("/rezervasyonlar")
def rezervasyon_ekle_api() -> ResponseReturnValue:
    """JSON isteğiyle yeni bir rezervasyon oluşturur."""
    depo = depoyu_al()
    yeni_rez, hata_yaniti = _rezervasyon_istek_dogrula(depo)
    if yeni_rez is None:
        assert hata_yaniti is not None
        return hata_yaniti
    yeni_id = depo.rezervasyon_ekle(yeni_rez)
    return rezervasyon_sozluge_cevir(yeni_rez, yeni_id), 201


@rezervasyon_bp.put("/rezervasyonlar/<int:rezervasyon_id>")
def rezervasyon_guncelle_api(rezervasyon_id: int) -> ResponseReturnValue:
    """JSON isteğiyle mevcut bir rezervasyonu günceller."""
    depo = depoyu_al()
    if depo.rezervasyon_getir(rezervasyon_id) is None:
        return {"hata": "Rezervasyon bulunamadı."}, 404
    guncel_rez, hata_yaniti = _rezervasyon_istek_dogrula(
        depo, haric_rezervasyon_id=rezervasyon_id
    )
    if guncel_rez is None:
        assert hata_yaniti is not None
        return hata_yaniti
    depo.rezervasyon_guncelle(rezervasyon_id, guncel_rez)
    return rezervasyon_sozluge_cevir(guncel_rez, rezervasyon_id), 200


@rezervasyon_bp.delete("/rezervasyonlar/<int:rezervasyon_id>")
def rezervasyon_sil_api(rezervasyon_id: int) -> ResponseReturnValue:
    """Belirtilen kimlikteki rezervasyonu siler."""
    if not depoyu_al().rezervasyon_sil(rezervasyon_id):
        return {"hata": "Rezervasyon bulunamadı."}, 404
    return {"mesaj": "Rezervasyon silindi."}, 200


def _rez_form_girdileri() -> dict[str, str]:
    """İstek formundan rezervasyon alanlarını temizleyerek alır."""
    return {
        "secili_saha_id": request.form.get("saha_id", "").strip(),
        "musteri_adi": request.form.get("musteri_adi", "").strip(),
        "tarih": request.form.get("tarih", "").strip(),
        "baslangic_saati": request.form.get("baslangic_saati", "").strip(),
        "bitis_saati": request.form.get("bitis_saati", "").strip(),
    }


def _form_tam_sayi(deger: str, alan: str) -> int:
    """Form metnini tam sayıya çevirir."""
    try:
        return int(deger)
    except ValueError as hata:
        raise ValueError(f"{alan} tam sayı olmalıdır.") from hata


def _aktif_saha_listesi(depo: DepoTipi) -> list[dict[str, object]]:
    """Form seçim kutusu için saha sözlüklerini döndürür."""
    return [saha_sozluge_cevir(saha, sid) for sid, saha in depo.sahalari_listele()]


def _form_hata_yaniti(
    depo: DepoTipi,
    girdiler: dict[str, str],
    hata_mesaji: str,
    durum_kodu: int,
) -> ResponseReturnValue:
    """Hatalı form gönderiminde girilen değerleri koruyarak form sayfası döner."""
    return (
        render_template(
            "rezervasyon_yeni.html",
            sahalar=_aktif_saha_listesi(depo),
            hata=hata_mesaji,
            **girdiler,
        ),
        durum_kodu,
    )


def _formdan_rezervasyon_olustur(
    depo: DepoTipi,
    girdiler: dict[str, str],
) -> tuple[Rezervasyon, None] | tuple[None, tuple[str, int]]:
    """Form alanlarını doğrular; hata varsa (mesaj, durum_kodu) döndürür."""
    try:
        saha_id = _form_tam_sayi(girdiler["secili_saha_id"], "Saha seçimi")
        baslangic = _form_tam_sayi(girdiler["baslangic_saati"], "Başlangıç saati")
        bitis = _form_tam_sayi(girdiler["bitis_saati"], "Bitiş saati")
    except ValueError as hata:
        return None, (str(hata), 400)
    saha = depo.saha_getir(saha_id)
    if saha is None:
        return None, ("Belirtilen saha bulunamadı.", 404)
    mevcutlar = [rez for _, rez in depo.rezervasyonlari_listele(saha_id=saha_id)]
    try:
        rez = rezervasyon_olustur(
            saha_id=saha_id,
            saha=saha,
            musteri_adi=girdiler["musteri_adi"],
            tarih=girdiler["tarih"],
            baslangic_saati=baslangic,
            bitis_saati=bitis,
            mevcutlar=mevcutlar,
        )
    except ValueError as hata:
        mesaj = str(hata)
        return None, (mesaj, _hata_durum_kodu(mesaj))
    return rez, None


@rezervasyon_bp.get("/web/rezervasyonlar")
def web_rezervasyon_listesi() -> ResponseReturnValue:
    """Rezervasyonları tarayıcı için HTML sayfasında listeler."""
    kayitlar = depoyu_al().rezervasyonlari_listele()
    rezervasyonlar = [rezervasyon_sozluge_cevir(rez, rid) for rid, rez in kayitlar]
    return render_template("rezervasyonlar.html", rezervasyonlar=rezervasyonlar), 200


@rezervasyon_bp.get("/web/rezervasyonlar/yeni")
def web_yeni_rezervasyon_formu() -> ResponseReturnValue:
    """Yeni rezervasyon eklemek için HTML form sayfasını döndürür."""
    return render_template(
        "rezervasyon_yeni.html",
        sahalar=_aktif_saha_listesi(depoyu_al()),
        secili_saha_id="1",
        musteri_adi="",
        tarih="2026-12-26",
        baslangic_saati="10",
        bitis_saati="12",
    ), 200


@rezervasyon_bp.post("/web/rezervasyonlar/yeni")
def web_yeni_rezervasyon_kaydet() -> ResponseReturnValue:
    """Form verisiyle yeni rezervasyon kaydeder ve listeye yönlendirir."""
    depo = depoyu_al()
    girdiler = _rez_form_girdileri()
    yeni_rez, hata_bilgisi = _formdan_rezervasyon_olustur(depo, girdiler)
    if yeni_rez is None:
        assert hata_bilgisi is not None
        mesaj, kod = hata_bilgisi
        return _form_hata_yaniti(depo, girdiler, mesaj, kod)
    depo.rezervasyon_ekle(yeni_rez)
    return redirect(url_for("rezervasyon_api.web_rezervasyon_listesi"))


@rezervasyon_bp.post("/web/rezervasyonlar/<int:rezervasyon_id>/sil")
def web_rezervasyon_sil(rezervasyon_id: int) -> ResponseReturnValue:
    """Web listesindeki iptal düğmesinden rezervasyonu siler."""
    if not depoyu_al().rezervasyon_sil(rezervasyon_id):
        return render_template("bulunamadi.html"), 404
    return redirect(url_for("rezervasyon_api.web_rezervasyon_listesi"))
