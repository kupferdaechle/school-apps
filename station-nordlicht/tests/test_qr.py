"""Die 25 QR-Codes (17 Rollen, 8 Ethik-Beobachtungen) sind fest: Sie werden einmal gedruckt und müssen für
immer auf dieselbe Adresse zeigen. Dieser Test hält Codes und Links fest und
prüft die Einzeldateien (SVG), die Liste (CSV) und das ZIP im Lehrkraft-Bereich."""
import csv
import io
import zipfile

import pytest

import build_qr
import config
from data import BEOBACHTER, ROLES

BASIS = "https://station-nordlicht.neilrichter.workers.dev/"

# Karte → Rollencode. Gedruckt ist gedruckt: Diese Liste nur ändern, wenn alle
# Rollenkarten neu gedruckt werden.
FESTE_CODES = {
    "N01": "sturm-falke",
    "N02": "eis-kompass",
    "N03": "blau-moewe",
    "N04": "frost-anker",
    "N05": "nord-lampe",
    "N06": "schnee-kessel",
    "N07": "wind-feder",
    "N08": "funk-kristall",
    "N09": "propeller-stern",
    "N10": "linse-nebel",
    "K11": "gletscher-uhr",
    "K12": "antenne-mond",
    "K13": "robbe-licht",
    "K14": "schalter-wal",
    "K15": "fass-polar",
    "K16": "puls-flocke",
    "K17": "kamera-fuchs",
    "B1": "eulen-blick",
    "B2": "lupen-tundra",
    "B3": "waage-krill",
    "B4": "notiz-pinguin",
    "B5": "spur-orca",
    "B6": "fernglas-moos",
    "B7": "zeugen-lot",
    "B8": "echo-firn",
}


def test_basis_url_ist_die_gedruckte():
    assert config.base_url() == BASIS


def test_rollencodes_sind_unveraendert():
    assert {build_qr.karte(r): r["code"] for r in ROLES + BEOBACHTER} == FESTE_CODES


@pytest.fixture(scope="module")
def lehrkraft(dist):
    return dist / "lehrkraft"


def qr_aus_svg(daten):
    """Rendert eine SVG-Datei und liest den QR-Code darin."""
    import pymupdf
    import zxingcpp
    from PIL import Image

    pix = pymupdf.open(stream=daten, filetype="svg")[0].get_pixmap(dpi=200)
    bild = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    funde = zxingcpp.read_barcodes(bild, formats=zxingcpp.BarcodeFormat.QRCode)
    return [f.text for f in funde]


def test_jede_svg_datei_enthaelt_genau_ihren_link(lehrkraft):
    dateien = sorted(p.name for p in (lehrkraft / "qr").glob("*.svg"))
    assert dateien == sorted(f"{k}_{c}.svg" for k, c in FESTE_CODES.items())
    for karte, code in FESTE_CODES.items():
        daten = (lehrkraft / "qr" / f"{karte}_{code}.svg").read_bytes()
        assert qr_aus_svg(daten) == [BASIS + "#" + code], karte


def test_csv_liste(lehrkraft):
    text = (lehrkraft / "qr" / build_qr.CSV_NAME).read_bytes().decode("utf-8")
    assert text.startswith("﻿"), "ohne BOM zeigt Excel die Umlaute falsch"
    zeilen = list(csv.DictReader(io.StringIO(text[1:]), delimiter=";"))
    assert [z["Karte"] for z in zeilen] == list(FESTE_CODES)
    assert len(zeilen) == 25
    for z, r in zip(zeilen, ROLES + BEOBACHTER):
        assert z["Code"] == FESTE_CODES[z["Karte"]]
        assert z["Link"] == BASIS + "#" + z["Code"]
        assert z["Ab Personen"] == str(max(r["n"], 8))
        if r in ROLES:
            assert (z["Nr"], z["Rolle"], z["Beruf"], z["Station"]) == (str(r["n"]), r["name"], r["job"], r["station"])
        else:
            assert (z["Nr"], z["Rolle"], z["Beruf"], z["Station"]) == (
                str(r["n"]), "Beobachtung " + z["Karte"], r["thema"], "Ethik-Beobachtung")


def test_zip_enthaelt_alle_dateien(lehrkraft):
    with zipfile.ZipFile(lehrkraft / build_qr.ZIP_NAME) as z:
        namen = sorted(z.namelist())
        assert namen == sorted([f"{k}_{c}.svg" for k, c in FESTE_CODES.items()] + [build_qr.CSV_NAME])
        for name in namen:
            assert z.read(name) == (lehrkraft / "qr" / name).read_bytes(), name


def test_lehrkraft_seite_verlinkt_zip_und_liste(lehrkraft):
    html = (lehrkraft / "index.html").read_text("utf-8")
    assert f'href="{build_qr.ZIP_NAME}"' in html
    assert f'href="qr/{build_qr.CSV_NAME}"' in html


@pytest.mark.parametrize("karte", list(FESTE_CODES))
def test_qr_link_oeffnet_die_rolle(browser, server, karte):
    """Jeder Link aus den Einzeldateien öffnet auf der Spielseite die richtige Rolle."""
    code = FESTE_CODES[karte]
    rolle = next(r for r in ROLES + BEOBACHTER if r["code"] == code)
    name = rolle["name"] if rolle in ROLES else "Beobachtung " + karte
    context = browser.new_context()
    page = context.new_page()
    page.goto(server + "#" + code)  # dieselbe Seite, nur lokal statt unter BASIS
    assert page.locator("#rolle h2").inner_text() == name
    context.close()
