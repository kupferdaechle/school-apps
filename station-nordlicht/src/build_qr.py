"""Die 25 festen QR-Codes als Einzeldateien: 17 Rollen und 8 Ethik-Beobachtungen.

Ein QR-Code pro Karte, Inhalt: Basis-URL + "#" + Code. Daraus entstehen
  - je eine SVG-Datei pro Karte (N01_sturm-falke.svg …, B1_eulen-blick.svg …, mit Ruhezone),
  - eine CSV-Liste (Excel-tauglich: Semikolon, UTF-8 mit BOM),
  - ein ZIP mit allen SVG-Dateien und der Liste.
Die Dateien hängen nur von Basis-URL und Rollencodes ab und brauchen keinen
Browser; build.py legt sie bei jedem Build neu an.
"""
import io
import zipfile

import qrcode
import qrcode.image.svg

import besetzung
from data import BEOBACHTER, ROLES

ZIP_NAME = "QR-Codes_Rollen_Station_Nordlicht.zip"  # Name bleibt: Links in Anleitungen
CSV_NAME = "QR-Codes_Rollen.csv"
SPALTEN = ["Nr", "Karte", "Rolle", "Beruf", "Station", "Ab Personen", "Code", "Link"]


def karte(r):
    if r in BEOBACHTER:
        return besetzung.beob_kurz(r)
    return ("N" if r["station"] == "Nordlicht" else "K") + f"{r['n']:02d}"


def eintraege():
    """Alle Karten als Zeilen-Daten: Rollen, dann Ethik-Beobachtung."""
    out = [dict(r=r, name=r["name"], job=r["job"], station=r["station"]) for r in ROLES]
    out += [dict(r=b, name=f"Beobachtung {besetzung.beob_kurz(b)}", job=b["thema"], station="Ethik-Beobachtung")
            for b in BEOBACHTER]
    return out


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
    zeilen = [SPALTEN] + [[e["r"]["n"], karte(e["r"]), e["name"], e["job"], e["station"],
                           max(e["r"]["n"], besetzung.MIN), e["r"]["code"], link(base_url, e["r"])]
                          for e in eintraege()]
    return "﻿" + "".join(";".join(zelle(v) for v in z) + "\r\n" for z in zeilen)


def build(base_url):
    """Liefert {Dateiname: Bytes}: 25 SVG-Dateien, die CSV-Liste und das ZIP mit allem."""
    files = {dateiname(e["r"]): svg(link(base_url, e["r"])).encode("utf-8") for e in eintraege()}
    files[CSV_NAME] = csv_text(base_url).encode("utf-8")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))  # fest: gleicher Inhalt = gleiches ZIP
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, files[name])
    files[ZIP_NAME] = buf.getvalue()
    return files
