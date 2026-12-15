"""Die 17 festen QR-Codes der Rollen als Einzeldateien.

Ein QR-Code pro Rolle, Inhalt: Basis-URL + "#" + Rollencode. Daraus entstehen
  - je eine SVG-Datei pro Rolle (N01_sturm-falke.svg …, mit Ruhezone),
  - eine CSV-Liste (Excel-tauglich: Semikolon, UTF-8 mit BOM),
  - ein ZIP mit allen SVG-Dateien und der Liste.
Die Dateien hängen nur von Basis-URL und Rollencodes ab und brauchen keinen
Browser; build.py legt sie bei jedem Build neu an.
"""
import io
import zipfile

import qrcode
import qrcode.image.svg

from data import ROLES

ZIP_NAME = "QR-Codes_Rollen_Station_Nordlicht.zip"
CSV_NAME = "QR-Codes_Rollen.csv"
SPALTEN = ["Nr", "Karte", "Rolle", "Beruf", "Station", "Code", "Link"]


def karte(r):
    return ("N" if r["station"] == "Nordlicht" else "K") + f"{r['n']:02d}"


def link(base_url, r):
    return base_url + "#" + r["code"]


def svg(data):
    """QR-Code als eigenständige SVG-Datei (weißer Grund, 4 Module Ruhezone, Fehlerkorrektur M)."""
    img = qrcode.make(data, image_factory=qrcode.image.svg.SvgPathFillImage, box_size=10, border=4,
                      error_correction=qrcode.constants.ERROR_CORRECT_M)
    return img.to_string(encoding="unicode")


def dateiname(r):
    return f"{karte(r)}_{r['code']}.svg"


def csv_text(base_url):
    def zelle(v):
        v = str(v)
        return '"' + v.replace('"', '""') + '"' if any(c in v for c in ';"\n') else v
    zeilen = [SPALTEN] + [[r["n"], karte(r), r["name"], r["job"], r["station"], r["code"], link(base_url, r)]
                          for r in ROLES]
    return "﻿" + "".join(";".join(zelle(v) for v in z) + "\r\n" for z in zeilen)


def build(base_url):
    """Liefert {Dateiname: Bytes}: 17 SVG-Dateien, die CSV-Liste und das ZIP mit allem."""
    files = {dateiname(r): svg(link(base_url, r)).encode("utf-8") for r in ROLES}
    files[CSV_NAME] = csv_text(base_url).encode("utf-8")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))  # fest: gleicher Inhalt = gleiches ZIP
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, files[name])
    files[ZIP_NAME] = buf.getvalue()
    return files
