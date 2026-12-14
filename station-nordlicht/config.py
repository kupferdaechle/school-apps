"""
Zentrale Einstellung für Station Nordlicht.

BASE_URL ist die Adresse der veröffentlichten Spielseite. Sie wird verwendet
  - in allen QR-Codes des Druck-PDFs (BASE_URL + "#" + Code),
  - in der Spielseite (canonical-Link) und im Lehrkraft-Bereich (Link + QR-Code).

Ändern: entweder DEFAULT_BASE_URL unten anpassen oder beim Build die
Umgebungsvariable NORDLICHT_BASE_URL setzen. Danach `python build.py`
ausführen: Das Druck-PDF wird dann neu erzeugt (dafür braucht es lokal
Playwright, siehe README.md).
"""
import os
from urllib.parse import urlsplit

DEFAULT_BASE_URL = "https://station-nordlicht.neilrichter.workers.dev/"


def base_url() -> str:
    url = os.environ.get("NORDLICHT_BASE_URL", "").strip() or DEFAULT_BASE_URL
    parts = urlsplit(url)
    local = parts.hostname in ("localhost", "127.0.0.1")
    if parts.scheme != "https" and not (parts.scheme == "http" and local):
        raise SystemExit(f"Basis-URL muss mit https:// beginnen: {url!r}")
    if parts.query or parts.fragment:
        raise SystemExit(f"Basis-URL darf weder ? noch # enthalten: {url!r}")
    return url if url.endswith("/") else url + "/"
