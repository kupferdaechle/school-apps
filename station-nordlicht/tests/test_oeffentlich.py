"""Öffentlicher Bereich (alles außer lehrkraft/): keine Lösungstexte, kein Verweis
auf den Lehrkraft-Bereich, auch nicht im Quelltext oder in den kodierten Daten."""
import base64
import re

from conftest import ROOT

TEACHER = "lehrkraft"


def loesung_fragmente():
    """Alle Sätze, Listenpunkte und Tabellenzellen aus LOESUNG.md mit mind. 20 Zeichen."""
    frags = []
    for line in (ROOT / "LOESUNG.md").read_text("utf-8").splitlines():
        line = re.sub(r"^[#\-*\s]+", "", line.strip())
        for part in re.split(r"\s*\|\s*|(?<=[.:])\s+", line):
            if len(part) >= 20 and not re.fullmatch(r"[-: ]+", part):
                frags.append(part)
    return frags


def oeffentliche_texte(dist):
    """(Datei, Text) für jede öffentliche Textdatei, plus die dekodierten Spieldaten."""
    out = []
    for p in sorted(dist.rglob("*")):
        rel = p.relative_to(dist).as_posix()
        if not p.is_file() or rel.split("/")[0] == TEACHER or p.suffix in (".woff2",):
            continue
        text = p.read_text("utf-8")
        out.append((rel, text))
        for blob in re.findall(r'atob\("([A-Za-z0-9+/=]+)"', text):
            daten = base64.b64decode(blob[::-1]).decode("utf-8")
            out.append((rel + " (dekodierte Spieldaten)", daten))
    return out


def test_fragmente_sind_sinnvoll():
    frags = loesung_fragmente()
    assert len(frags) > 30
    assert any("schob um 22:41 den Außenriegel" in f for f in frags)


def test_keine_loesung_im_oeffentlichen_bereich(dist):
    texte = oeffentliche_texte(dist)
    assert any("dekodierte" in name for name, _ in texte), "Spieldaten nicht gefunden"
    treffer = [(name, f) for name, t in texte for f in loesung_fragmente() if f in t]
    assert treffer == [], f"Lösungstext öffentlich gefunden: {treffer}"
    for wort in ["Täterin", "Tatfenster", "Verdächtige mit Gelegenheit", "Mitverantwortung", "LOESUNG"]:
        assert not [n for n, t in texte if wort in t], f"„{wort}“ steht im öffentlichen Bereich"


def test_spielseite_verweist_nicht_auf_lehrkraft_bereich(dist):
    html = (dist / "index.html").read_text("utf-8")
    assert TEACHER not in html.lower()
    assert "spielleitung" not in html.lower()


def test_lehrkraft_bereich_enthaelt_ganze_loesung(dist):
    import html as h
    seite = h.unescape((dist / TEACHER / "index.html").read_text("utf-8"))
    fehlt = [f for f in loesung_fragmente() if f not in seite]
    assert fehlt == [], f"Fehlt im Lehrkraft-Bereich: {fehlt}"


def test_service_worker_speichert_lehrkraft_bereich_nicht(dist):
    sw = (dist / "sw.js").read_text("utf-8")
    assert 'rel.startsWith("lehrkraft")' in sw
    assets = re.search(r"const ASSETS = (\[.*?\]);", sw).group(1)
    assert TEACHER not in assets
