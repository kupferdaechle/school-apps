"""Laufwege für den Zeitschieber: nur Belegtes, lückenlos geordnet, Räume passen."""
import re

import pytest

from data import ROLES
from laufwege import BIS, LAUFWEGE, MOMENTE, RIEGEL, VAHL, VON
from orte import ABEND_ORTE, RAEUME

ROLLE = {r["n"]: r for r in ROLES}


def minuten(t):
    h, m = map(int, t.split(":"))
    return h * 60 + m


def station(person):
    return VAHL["station"] if person == "vahl" else ROLLE[person]["station"]


def zeitraeume(n):
    """Je Zeiteintrag der Rolle: (von, bis, räume). Ein Zeitpunkt gilt bis zum nächsten Eintrag."""
    abend = ROLLE[n]["abend"]
    out = []
    for i, (t, _text) in enumerate(abend):
        zeiten = [minuten(x) for x in re.findall(r"\d\d:\d\d", t)]
        a = zeiten[0]
        if len(zeiten) > 1:
            b = zeiten[-1] + (24 * 60 if zeiten[-1] < a else 0)
        elif i + 1 < len(abend):
            b = minuten(re.findall(r"\d\d:\d\d", abend[i + 1][0])[0])
            b += 24 * 60 if b < a else 0  # nächster Eintrag am Morgen (z. B. 07:10)
        else:
            b = 30 * 60
        out.append((a, b, ABEND_ORTE[n][i] or []))
    return out


def test_alle_personen_dabei():
    assert set(LAUFWEGE) == {"vahl"} | set(ROLLE)


@pytest.mark.parametrize("person", list(LAUFWEGE))
def test_abschnitte_geordnet_und_im_richtigen_plan(person):
    ende = 0
    for von, bis, raum, nahe, sicher, quelle in LAUFWEGE[person]:
        assert minuten(von) < minuten(bis), (person, von)
        assert minuten(von) >= ende, f"{person}: {von} überlappt den Abschnitt davor"
        ende = minuten(bis)
        assert RAEUME[raum]["station"] == station(person), (person, raum)
        if nahe:
            assert RAEUME[nahe]["station"] == station(person), (person, nahe)
        assert isinstance(sicher, bool)


@pytest.mark.parametrize("person", [n for n in LAUFWEGE if n != "vahl"])
def test_sichere_abschnitte_sind_belegt(person):
    """Jeder sichere Abschnitt überschneidet sich mit einem Zeiteintrag der Quelle, der diesen Raum nennt."""
    for von, bis, raum, nahe, sicher, quelle in LAUFWEGE[person]:
        if not sicher:
            continue
        belege = zeitraeume(quelle or person)
        s, e = minuten(von), minuten(bis)
        treffer = [(a, b) for a, b, orte in belege if s <= b and e > a and (raum in orte or nahe in orte)]
        assert treffer, f"Rolle {person} {von}–{bis} in {raum}: kein Zeiteintrag belegt das"


def test_vahl_wie_in_der_loesung():
    with open("LOESUNG.md", encoding="utf-8") as f:
        loesung = f.read()
    for zeit in ("22:10–22:22", "22:24", "22:27", "22:28–22:35", "22:40"):
        assert f"| {zeit} | " in loesung and "Vahl" in loesung.split(f"| {zeit} | ")[1].split("\n")[0], zeit
    assert ("22:40", "23:11", "kuehlkammer", None, True, "loesung") in LAUFWEGE["vahl"]


def test_riegel_und_momente():
    assert RIEGEL == "22:41"
    ana = [a for a in LAUFWEGE[3] if a[0] == RIEGEL][0]
    assert ana[2:4] == ("flur-labor", "kuehlkammer")
    for t, _ in MOMENTE:
        assert minuten(VON) <= minuten(t) <= minuten(BIS)
