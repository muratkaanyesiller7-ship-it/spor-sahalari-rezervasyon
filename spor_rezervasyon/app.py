"""Spor Sahaları Rezervasyon Sistemi Flask uygulaması."""

import os
from typing import cast

from flask import Flask
from flask.json.provider import DefaultJSONProvider
from flask.typing import ResponseReturnValue

from spor_rezervasyon.depo import depo_olustur
from spor_rezervasyon.rezervasyon_api import rezervasyon_bp
from spor_rezervasyon.saha_api import saha_bp
from spor_rezervasyon.veritabani import sqlite_depo_olustur


def ana_sayfa_api() -> ResponseReturnValue:
    """API kök uç noktası için durum bilgisini döndürür."""
    return {"uygulama": "Spor Sahaları Rezervasyon API", "durum": "calisiyor"}, 200


def _bulunamadi_hatasi(_hata: Exception) -> ResponseReturnValue:
    """Tanımsız adreslerde HTML yerine JSON 404 yanıtı döndürür."""
    return {"hata": "İstenen adres bulunamadı."}, 404


def _metot_izinsiz_hatasi(_hata: Exception) -> ResponseReturnValue:
    """Desteklenmeyen HTTP metotlarında JSON 405 yanıtı döndürür."""
    return {"hata": "Bu adres için HTTP metodu desteklenmiyor."}, 405


def app_olustur(
    baslangic_verisi: bool = True,
    veritabani_yolu: str | None = None,
) -> Flask:
    """Flask uygulamasını yapılandırır ve Blueprint'leri kaydeder."""
    uygulama = Flask(__name__)
    json_saglayici = cast(DefaultJSONProvider, uygulama.json)
    json_saglayici.ensure_ascii = False
    json_saglayici.sort_keys = False
    uygulama.extensions["depo"] = (
        sqlite_depo_olustur(veritabani_yolu, baslangic_verisi=baslangic_verisi)
        if veritabani_yolu is not None
        else depo_olustur(baslangic_verisi=baslangic_verisi)
    )
    uygulama.add_url_rule("/", endpoint="ana_sayfa", view_func=ana_sayfa_api)
    uygulama.register_blueprint(saha_bp)
    uygulama.register_blueprint(rezervasyon_bp)
    uygulama.register_error_handler(404, _bulunamadi_hatasi)
    uygulama.register_error_handler(405, _metot_izinsiz_hatasi)
    return uygulama


app = app_olustur(veritabani_yolu=os.environ.get("SPOR_DB_YOLU"))

if __name__ == "__main__":  # pragma: no cover
    varsayilan_db = os.environ.get("SPOR_DB_YOLU", "spor_sahalari.db")
    app_olustur(veritabani_yolu=varsayilan_db).run(debug=True)
