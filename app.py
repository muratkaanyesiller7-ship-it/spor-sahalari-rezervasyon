"""Gunicorn ve doğrudan çalıştırma için uygulama giriş noktası."""

import os

from spor_rezervasyon.app import app_olustur

app = app_olustur(veritabani_yolu=os.environ.get("SPOR_DB_YOLU", "spor_sahalari.db"))

if __name__ == "__main__":  # pragma: no cover
    app.run()
