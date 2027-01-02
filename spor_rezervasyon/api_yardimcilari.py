"""Flask API uç noktaları için ortak istek doğrulama yardımcıları."""

from typing import cast

from flask import current_app, request

from spor_rezervasyon.depo import VeriDeposu
from spor_rezervasyon.veritabani import SqliteDeposu

DepoTipi = VeriDeposu | SqliteDeposu


def depoyu_al() -> DepoTipi:
    """Aktif Flask uygulamasına bağlı veri deposunu döndürür."""
    return cast(DepoTipi, current_app.extensions["depo"])


def json_nesnesi_al() -> dict[str, object] | None:
    """İstek gövdesindeki JSON nesnesini sözlük olarak okur."""
    ham: object = request.get_json(silent=True)
    if not isinstance(ham, dict):
        return None
    return ham


def zorunlu_metin_al(veri: dict[str, object], alan: str) -> str:
    """Belirtilen alanın metin tipinde olduğunu doğrular."""
    deger = veri.get(alan)
    if not isinstance(deger, str):
        raise ValueError(f"{alan} alanı metin olmalıdır.")
    return deger


def tam_sayi_al(
    veri: dict[str, object],
    alan: str,
    varsayilan: int | None = None,
) -> int:
    """Tam sayı alanını doğrular; varsayılan verilmişse eksik durumda onu döner."""
    deger = veri.get(alan) if varsayilan is None else veri.get(alan, varsayilan)
    if isinstance(deger, bool) or not isinstance(deger, int):
        raise ValueError(f"{alan} alanı tam sayı olmalıdır.")
    return deger
