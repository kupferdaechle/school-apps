"""Rollenkarten (beidseitig), Druck-PDF und Notfallmappe: vollständig, nichts abgeschnitten,
Fingerabdruck passt (sonst bräuchte der Cloudflare-Build einen Browser)."""
import hashlib
import json
import re

import pytest

import besetzung
import build_print
from build_page import ERSATZ_WORT, SCHLUSS, SCHLUSS_BEOB
from conftest import ROOT
from data import (ARGUS, AUSSAGEN, BEOB_AUFTRAG, BEOB_UPD, BEOB_UPD_ZIEL, BEOB_ZIEL, BEOBACHTER, INTRO, ROLES,
                  RULES, UPD)

DRUCK = ROOT / "druck"
FONTS = ROOT / "assets" / "fonts" / "druck"


def norm(text):
    """Leerraum vereinheitlichen; Zeilenumbruch nach Bindestrich (K-|KAMMER) zählt nicht."""
    return re.sub(r"-\s+", "-", " ".join(text.split()))


@pytest.fixture(scope="module")
def notfall_text(dist):
    import pymupdf
    pdf = pymupdf.open(dist / "lehrkraft" / "Notfallmappe_Station_Nordlicht.pdf")
    return [norm(s.get_text()) for s in pdf]


def test_fingerabdruck_passt():
    """Alle PDFs in druck/ passen zu den aktuellen Druckvorlagen."""
    import build_plans
    import config
    fp = json.loads((DRUCK / "fingerabdruck.json").read_text("utf-8"))
    sha = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()
    karten, _ = build_print.build_karten(config.base_url(), build_print.font_css(FONTS))
    druck, _ = build_print.build(build_plans.build(), build_print.font_css(FONTS))
    notfall, _ = build_print.build_notfall(build_print.font_css(FONTS))
    assert fp["base_url"] == config.base_url()
    assert fp["rollenkarten_sha256"] == sha(karten), "Rollenkarten veraltet: python build.py lokal laufen lassen"
    assert fp["druckvorlage_sha256"] == sha(druck), "Druck-PDF veraltet: python build.py lokal laufen lassen"
    assert fp["notfallmappe_sha256"] == sha(notfall), "Notfallmappe veraltet: python build.py lokal laufen lassen"


ALLE_KARTEN = [build_print.num(r) for r in ROLES] + [besetzung.beob_kurz(b) for b in BEOBACHTER]


def test_rollenkarten_seiten():
    """Je Bogen erst die Vorderseite (QR), dann die Rückseite (Name), alle 25 Karten genau einmal."""
    _, info = build_print.build_karten("x")
    assert len(info) == 14
    assert [a for a, _ in info] == ["Rollenkarten Vorderseite", "Rollenkarten Rückseite"] * 7
    vorne = [k for art, ks in info if art.endswith("Vorderseite") for k in ks if k]
    hinten = [k for art, ks in info if art.endswith("Rückseite") for k in ks if k]
    assert vorne == ALLE_KARTEN and sorted(hinten) == sorted(ALLE_KARTEN)


@pytest.fixture(scope="module")
def karten_pdf(dist):
    import pymupdf
    return pymupdf.open(dist / "lehrkraft" / "Rollenkarten_QR_Station_Nordlicht.pdf")


def feld(seite, wort):
    """(Zeile, Spalte) des 2x2-Feldes, in dem das Wort auf der Seite steht."""
    treffer = {(int((w[1] + w[3]) / 2 > seite.rect.height / 2), int((w[0] + w[2]) / 2 > seite.rect.width / 2))
               for w in seite.get_text("words") if w[4] == wort}
    assert len(treffer) == 1, (wort, treffer)  # B1 steht zweimal da (Nummer und Name), aber im selben Feld
    return treffer.pop()


@pytest.mark.parametrize("k", range(25), ids=lambda k: ALLE_KARTEN[k])
def test_rueckseite_liegt_hinter_vorderseite(karten_pdf, k):
    """Beim Wenden an der langen Kante landet die Rückseite genau hinter ihrer QR-Seite
    (gleiche Zeile, Spalte gespiegelt), mit Name, Beruf und ab wie vielen Personen."""
    r = (ROLES + BEOBACHTER)[k]
    nr = ALLE_KARTEN[k]
    vorne, hinten = karten_pdf[2 * (k // 4)], karten_pdf[2 * (k // 4) + 1]
    z, s = feld(vorne, r["code"])
    assert feld(hinten, nr) == (z, 1 - s)
    text = norm(hinten.get_text())
    name = r["name"] if r in ROLES else f"Beobachtung {nr}"
    job = r["job"] if r in ROLES else r["thema"]
    ab = max(r["n"], besetzung.MIN)
    assert norm(name) in text and norm(job) in text and f"ab {ab} Personen" in text


def test_qr_seiten_ohne_namen(karten_pdf):
    """Auf der QR-Seite steht kein Name: Beim verdeckten Ziehen sieht niemand, wen er zieht."""
    for i in range(0, karten_pdf.page_count, 2):
        text = norm(karten_pdf[i].get_text())
        assert not [r["name"] for r in ROLES if norm(r["name"]) in text], f"S. {i + 1}"
    rueck = norm(" ".join(karten_pdf[i].get_text() for i in range(1, karten_pdf.page_count, 2)))
    assert "Beim Ziehen liegt diese Seite unten." in rueck
    alles = norm(" ".join(s.get_text() for s in karten_pdf))
    assert ERSATZ_WORT not in alles and "aurora-" not in alles and "argus-" not in alles


def test_druck_pdf(dist):
    import pymupdf
    pdf = pymupdf.open(dist / "lehrkraft" / "Druckmaterial_Station_Nordlicht.pdf")
    _, info = build_print.build({"nordlicht": "", "kapfrost": ""})
    # 3 Seiten Namensschilder, 2 Pläne, Ermittlungsbogen, Beobachtungsbogen
    assert pdf.page_count == len(info) == 7
    schilder = [k for art, ks in info if art == "Namensschilder" for k in ks]
    assert schilder == ALLE_KARTEN
    text = norm(" ".join(s.get_text() for s in pdf))
    assert "Server" not in text and "aurora-" not in text and "argus-" not in text
    assert ERSATZ_WORT not in text, "Ersatzcode gehört nicht auf Material für Schüler"
    for b in BEOBACHTER:
        assert norm(b["thema"]) in text


def test_notfallmappe_seiten(notfall_text):
    _, info = build_print.build_notfall()
    assert len(notfall_text) == len(info) == 35
    deck = notfall_text[0]
    for art in ("Lagebericht und Spielregeln S. 2", "Rollenblätter Station Nordlicht N01–N10 S. 3–12",
                "Rollenblätter Kap Frost K11–K17 S. 13–19", "Aussagen fehlender Personen S. 20",
                "Beobachtungsaufträge B1–B8 S. 21–24", "ARGUS-Protokoll S. 25", "Update-Zettel N01–K17 S. 26–35"):
        assert art in deck
    assert f"{ERSATZ_WORT}-14" in deck and "8 bis 25" in deck


def test_notfallmappe_lage_und_argus(notfall_text):
    assert norm(INTRO) in notfall_text[1]
    for regel in RULES:
        assert norm(regel) in notfall_text[1]
    for zeit, eintrag in ARGUS:
        assert norm(zeit) in notfall_text[24] and norm(eintrag) in notfall_text[24]
    assert norm(SCHLUSS) in notfall_text[24] and norm(SCHLUSS_BEOB) in notfall_text[24]


def test_notfallmappe_aussagen(notfall_text):
    seite = notfall_text[19]
    assert seite.startswith("Für alle · nur bei kleinen Gruppen Aussagen")
    for nr, text in AUSSAGEN.items():
        assert norm(text) in seite
        assert f"spielt {besetzung.spanne(besetzung.MIN, nr - 1)} nicht mit".lower() in seite.lower()  # Überschrift in Versalien


@pytest.mark.parametrize("b", BEOBACHTER, ids=lambda b: b["code"])
def test_beobachtungsauftrag(notfall_text, b):
    """Jeder Auftrag steht vollständig auf genau einer Seite."""
    k = besetzung.beob_kurz(b)
    seiten = [s for s in notfall_text[20:24] if f"Beobachtung {k}: {norm(b['thema'])}" in s]
    assert len(seiten) == 1
    teil = seiten[0].split(f"Beobachtung {k}: ")[1].split("Ethik-Beobachtung · ab")[0]
    for x in [norm(BEOB_AUFTRAG), norm(besetzung.beob_platz(b)), norm(BEOB_UPD), norm(BEOB_UPD_ZIEL), norm(BEOB_ZIEL)]:
        assert x in teil
    for f in b["fragen"]:
        assert norm(f) in teil


@pytest.mark.parametrize("r", ROLES, ids=lambda r: r["code"])
def test_rollenblatt_vollstaendig(notfall_text, r):
    """Jede Rolle steht auf genau einer eigenen Seite, mit allem, was das Handy zeigt."""
    seite = notfall_text[1 + ROLES.index(r) + 1]
    station = "Station Nordlicht" if r["station"] == "Nordlicht" else "Außencamp Kap Frost"
    assert seite.startswith(f"{station} {build_print.num(r)} {r['name']} {r['job']}")  # Kopf dieser Rolle
    for teil in (r["name"], r["job"], r["public"], r["vahl"], r["weiss"], r["geheimnis"], r["ziel"]):
        assert norm(teil) in seite
    for zeit, text in r["abend"]:
        assert norm(zeit) in seite and norm(text) in seite


def zettel(notfall_text):
    """Die einzelnen Update-Zettel (drei pro Seite) als Texte."""
    return ["ARGUS-Update · " + z for s in notfall_text[25:] for z in s.split("ARGUS-Update · ")[1:]]


def test_alle_zettel_da(notfall_text):
    soll = sum(len(besetzung.update_varianten(r["n"])) for r in ROLES)
    assert len(zettel(notfall_text)) == soll == 26
    _, info = build_print.build_notfall()
    assert [k for art, ks in info if art == "Update-Zettel" for k in ks] == [
        build_print.num(r) for r in ROLES for _v in besetzung.update_varianten(r["n"])]


@pytest.mark.parametrize("r", ROLES, ids=lambda r: r["code"])
def test_update_zettel(notfall_text, r):
    """Für jede Gruppengröße gibt es genau einen passenden Zettel mit dem Text, den das Handy zeigt."""
    alle = zettel(notfall_text)
    for von, bis, text in besetzung.update_varianten(r["n"]):
        kopf = f"ARGUS-Update · {besetzung.spanne(von, bis)} {build_print.num(r)} {r['name']}"
        treffer = [z for z in alle if z.startswith(kopf)]
        assert len(treffer) == 1, kopf
        assert norm(text) in treffer[0] and norm(UPD[r["n"]]["ziel"]) in treffer[0]
    abgedeckt = [n for n in range(besetzung.MIN, besetzung.MAX + 1) if besetzung.spielt(r["n"], n)
                 for von, bis, _t in besetzung.update_varianten(r["n"]) if (von or 0) <= n <= (bis or 99)]
    assert abgedeckt == [n for n in range(besetzung.MIN, besetzung.MAX + 1) if besetzung.spielt(r["n"], n)]


def test_nichts_abgeschnitten(browser):
    """Kein Blatt und kein Zettel läuft über (sonst schneidet der Druck Text ab)."""
    html, _ = build_print.build_notfall(build_print.font_css(FONTS))
    page = browser.new_page()
    page.set_content(html)
    page.evaluate("document.fonts.ready.then(() => true)")
    ueber = page.evaluate("""() => [...document.querySelectorAll('.sheet,.z,.b')].filter(e => {
        if (e.scrollHeight > e.clientHeight + 1) return true;
        const f = e.querySelector(':scope > .fuss');
        if (!f) return false;
        const inhalt = [...e.children].filter(k => k !== f).pop();
        return inhalt.getBoundingClientRect().bottom > f.getBoundingClientRect().top - 4;
    }).map(e => e.innerText.slice(0, 60))""")
    page.close()
    assert ueber == []


def test_lehrkraft_verlinkt_alle_pdfs(dist):
    lk = (dist / "lehrkraft" / "index.html").read_text("utf-8")
    assert 'href="Rollenkarten_QR_Station_Nordlicht.pdf"' in lk
    assert 'href="Notfallmappe_Station_Nordlicht.pdf"' in lk
    assert 'href="Druckmaterial_Station_Nordlicht.pdf"' in lk
    assert "Server-Karten" not in lk
    assert "Notfallmappe" not in (dist / "index.html").read_text("utf-8")
    assert "Rollenkarten_QR" not in (dist / "index.html").read_text("utf-8")
