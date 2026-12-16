"""Jeder Code aus data.py öffnet auf der Spielseite das Richtige, und die
25 QR-Codes im Druck-PDF zeigen auf die Rollen- und Beobachtungscodes unter der
Basis-URL. Die ARGUS-Einzelcodes alter Server-Karten (aurora- = 17 Personen,
argus- = 10 Personen) bleiben gültig; gedruckt werden sie nicht mehr."""
import pytest

import besetzung
import config
from data import BEOB_ZIEL, BEOBACHTER, ROLES, UPD

ROLLE = {r["n"]: r for r in ROLES}
BEOB = {b["n"]: b for b in BEOBACHTER}


def erwartete_codes():
    """code → (Nummer, Art, Anzahl): r = Rolle, b = Beobachtung, a = Rolle mit ARGUS für Anzahl"""
    codes = {}
    for r in ROLES:
        codes[r["code"]] = (r["n"], "r", None)
        codes["aurora-" + r["code"]] = (r["n"], "a", 17)
        if r["station"] == "Nordlicht":
            codes["argus-" + r["code"]] = (r["n"], "a", 10)
    for b in BEOBACHTER:
        codes[b["code"]] = (b["n"], "b", None)
    return codes


CODES = erwartete_codes()


def test_es_sind_52_codes():
    assert len(CODES) == 52  # 17 Rollen + 8 Beobachtung + 17 aurora- + 10 argus-


@pytest.fixture(scope="module")
def page(browser, server):
    context = browser.new_context()
    p = context.new_page()
    p.goto(server)
    yield p
    context.close()


def pruefe(page, url, code):
    """Öffnet url (Spielseite mit #code) frisch und prüft Rolle und ggf. Server-Update."""
    n, art, anzahl = CODES[code]
    page.evaluate("sessionStorage.clear()")
    page.goto("about:blank")
    page.goto(url)
    assert page.locator("#e").inner_text() == "", f"{code}: Fehlermeldung statt Rolle"
    if art == "b":
        assert page.locator("#rolle h2").inner_text() == f"Beobachtung {besetzung.beob_kurz(BEOB[n])}", code
        assert page.locator("#rolle .job").inner_text() == BEOB[n]["thema"], code
        assert page.locator("#rolle .goal p").inner_text() == BEOB_ZIEL, code
        assert page.locator("#server").count() == 0
        return
    r, upd = ROLLE[n], UPD[n]
    assert page.locator("#rolle h2").inner_text() == r["name"], code
    assert page.locator("#rolle .goal p").inner_text() == r["ziel"], code
    if art == "r":
        assert page.locator("#server").count() == 0, f"{code}: Rollencode zeigt schon das Server-Update"
    else:
        text = besetzung.update_text(n, anzahl)
        assert page.locator("#server .blk p").inner_text() == text, f"{code}: falsches Server-Update"
        assert page.locator("#server .goal p").inner_text() == upd["ziel"], code


@pytest.mark.parametrize("code", sorted(CODES))
def test_code_oeffnet_richtige_rolle(page, server, code):
    pruefe(page, server + "#" + code, code)


def test_eingabefeld_verzeiht_gross_und_leerzeichen(page, server):
    page.goto(server)
    page.click("#t-lage")
    page.fill("#c", "  Sturm Falke ")
    page.click("#f button")
    assert page.locator("#rolle h2").inner_text() == "Dr. Maren Okafor"


# Handy-Tastaturen ersetzen Bindestriche gern durch Gedankenstriche oder Ähnliches.
@pytest.mark.parametrize("getippt", [
    "aurora–frost–anker",   # Halbgeviertstrich (iPhone "Intelligente Interpunktion")
    "aurora—frost—anker",   # Geviertstrich
    "aurora‑frost‑anker",   # geschützter Bindestrich
    "aurora−frost−anker",   # Minuszeichen
    "aurora--frost-anker",  # doppelt getippt
    "Aurora_Frost_Anker",
    "-aurora-frost-anker-",
])
def test_eingabefeld_verzeiht_andere_striche(page, server, getippt):
    page.goto(server)
    page.click("#t-lage")
    page.fill("#c", getippt)
    page.click("#f button")
    assert page.locator("#e").inner_text() == ""
    assert page.locator("#rolle h2").inner_text() == "Jonas Brandt"
    assert page.locator("#server").count() == 1


def test_unbekannter_code_meldet_fehler(page, server):
    page.goto(server + "#gibt-es-nicht")
    assert "Diesen Code gibt es nicht" in page.locator("#e").inner_text()


def qr_codes_im_pdf(pdf_path):
    import pymupdf
    import zxingcpp
    from PIL import Image

    gefunden = []
    for nr, seite in enumerate(pymupdf.open(pdf_path), 1):
        pix = seite.get_pixmap(dpi=150)
        bild = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        text = seite.get_text()
        for qr in zxingcpp.read_barcodes(bild, formats=zxingcpp.BarcodeFormat.QRCode):
            gefunden.append((nr, qr.text, text))
    return gefunden


def test_qr_codes_im_druck_pdf(dist, page, server):
    base = config.base_url()
    funde = qr_codes_im_pdf(dist / "lehrkraft" / "Rollenkarten_QR_Station_Nordlicht.pdf")
    karten = {c for c, (_n, art, _a) in CODES.items() if art in "rb"}
    assert len(funde) == 25, f"{len(funde)} statt 25 QR-Codes gefunden (Rollen- und Beobachtungskarten)"

    codes = []
    for seite, url, seitentext in funde:
        assert url.startswith(base + "#"), f"S. {seite}: QR zeigt auf {url}, erwartet {base}#…"
        code = url[len(base) + 1:]
        assert code in CODES, f"S. {seite}: QR enthält ungültigen Code {code!r}"
        assert code in seitentext.split(), f"S. {seite}: Code {code} steht nicht lesbar neben dem QR-Code"
        codes.append(code)
        # Die QR-Adresse auf den lokalen Server umbiegen und dort öffnen
        pruefe(page, server + "#" + code, code)
    assert sorted(codes) == sorted(karten), "Nicht jede Karte hat genau einen QR-Code"
