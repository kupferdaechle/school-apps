"""Druck-PDF ohne Server-Karten und Notfallmappe: vollständig, nichts abgeschnitten,
Fingerabdruck passt (sonst bräuchte der Cloudflare-Build einen Browser)."""
import hashlib
import json
import re

import pytest

import build_print
from build_page import ERSATZ, SCHLUSS
from conftest import ROOT
from data import ARGUS, INTRO, ROLES, RULES, UPD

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
    """Beide PDFs in druck/ passen zu den aktuellen Druckvorlagen."""
    import build_plans
    import config
    fp = json.loads((DRUCK / "fingerabdruck.json").read_text("utf-8"))
    sha = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()
    druck, _ = build_print.build(config.base_url(), build_plans.build(), build_print.font_css(FONTS))
    notfall, _ = build_print.build_notfall(build_print.font_css(FONTS))
    assert fp["base_url"] == config.base_url()
    assert fp["druckvorlage_sha256"] == sha(druck), "Druck-PDF veraltet: python build.py lokal laufen lassen"
    assert fp["notfallmappe_sha256"] == sha(notfall), "Notfallmappe veraltet: python build.py lokal laufen lassen"


def test_druck_pdf_ohne_server_karten(dist):
    import pymupdf
    pdf = pymupdf.open(dist / "lehrkraft" / "Druckmaterial_Station_Nordlicht.pdf")
    _, info = build_print.build("x", {"nordlicht": "", "kapfrost": ""})
    assert pdf.page_count == len(info) == 10  # 5 Rollenkarten, 2 Namensschilder, 2 Pläne, Ermittlungsbogen
    text = " ".join(s.get_text() for s in pdf)
    assert "Server" not in text and "aurora-" not in text and "argus-" not in text


def test_notfallmappe_seiten(notfall_text):
    _, info = build_print.build_notfall()
    assert len(notfall_text) == len(info) == 30
    deck = notfall_text[0]
    for art in ("Lagebericht und Spielregeln S. 2", "Rollenblätter Station Nordlicht N01–N10 S. 3–12",
                "Rollenblätter Kap Frost K11–K17 S. 13–19", "ARGUS-Protokoll S. 20",
                "Update-Zettel mit Kap Frost N01–K17 S. 21–26", "Update-Zettel nur Nordlicht N01–N10 S. 27–30"):
        assert art in deck
    for code in ERSATZ:
        assert code in deck


def test_notfallmappe_lage_und_argus(notfall_text):
    assert norm(INTRO) in notfall_text[1]
    for regel in RULES:
        assert norm(regel) in notfall_text[1]
    for zeit, eintrag in ARGUS:
        assert norm(zeit) in notfall_text[19] and norm(eintrag) in notfall_text[19]
    assert norm(SCHLUSS) in notfall_text[19]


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


@pytest.mark.parametrize("r", ROLES, ids=lambda r: r["code"])
def test_update_zettel(notfall_text, r):
    zettel = notfall_text[20:]
    u = UPD[r["n"]]
    mit_kf = [s for s in zettel[:6] if norm(u["u"]) in s]
    assert len(mit_kf) == 1 and norm(u["ziel"]) in mit_kf[0]
    nur_n = [s for s in zettel[6:] if norm(u.get("v", u["u"])) in s]
    assert len(nur_n) == (1 if r["station"] == "Nordlicht" else 0)


def test_nichts_abgeschnitten(browser):
    """Kein Blatt und kein Zettel läuft über (sonst schneidet der Druck Text ab)."""
    html, _ = build_print.build_notfall(build_print.font_css(FONTS))
    page = browser.new_page()
    page.set_content(html)
    page.evaluate("document.fonts.ready.then(() => true)")
    ueber = page.evaluate("""() => [...document.querySelectorAll('.sheet,.z')].filter(e => {
        if (e.scrollHeight > e.clientHeight + 1) return true;
        const f = e.querySelector(':scope > .fuss');
        if (!f) return false;
        const inhalt = [...e.children].filter(k => k !== f).pop();
        return inhalt.getBoundingClientRect().bottom > f.getBoundingClientRect().top - 4;
    }).map(e => e.innerText.slice(0, 60))""")
    page.close()
    assert ueber == []


def test_lehrkraft_verlinkt_beide_pdfs(dist):
    lk = (dist / "lehrkraft" / "index.html").read_text("utf-8")
    assert 'href="Notfallmappe_Station_Nordlicht.pdf"' in lk
    assert 'href="Druckmaterial_Station_Nordlicht.pdf"' in lk
    assert "Server-Karten" not in lk
    assert "Notfallmappe" not in (dist / "index.html").read_text("utf-8")
