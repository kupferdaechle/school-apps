"""Räume der Pläne und Zuordnung der Zeiteinträge (orte.py) passen zu data.py
und zu den Plan-SVGs."""
import re
from collections import Counter

import build_plans
from data import ARGUS, ROLES
from orte import ABEND_ORTE, ARGUS_ORTE, KAPFROST, NORDLICHT, RAEUME

PLAENE = build_plans.build()
STATION_PLAN = {NORDLICHT: "nordlicht", KAPFROST: "kapfrost"}

# Einträge ohne Ortsangabe im Text: Die Lehrkraft entscheidet, ob und wo sie
# auf dem Plan erscheinen. Ändert sich diese Liste, war das Absicht.
OHNE_ORT = {
    (1, 1), (1, 2),  # Okafor 20:35 Treibstoffbericht, 20:41 Mail
    (2, 1),          # Larsen 20:41 Mail
    (8, 1),          # Haller 21:15 Satellitentelefonat
    (10, 1),         # Torres 21:31 Flurkamera aus
    (11, 0),         # Achterberg 22:30 Funkspruch
    (12, 1),         # Baumann 22:30 Funkspruch
    (13, 0),         # Demir 22:38 Nachricht
    (15, 0),         # Roth 20:30 Treibstoffbericht
}


def test_jede_raum_id_steht_genau_einmal_im_richtigen_plan():
    for station, plan in STATION_PLAN.items():
        ids = Counter(re.findall(r'data-raum="([^"]+)"', PLAENE[plan]))
        erwartet = {rid for rid, r in RAEUME.items() if r["station"] == station}
        assert set(ids) == erwartet, plan
        assert all(n == 1 for n in ids.values()), f"{plan}: doppelt {[i for i, n in ids.items() if n > 1]}"


def test_jeder_zeiteintrag_hat_eine_zuordnung():
    assert set(ABEND_ORTE) == {r["n"] for r in ROLES}
    for r in ROLES:
        assert len(ABEND_ORTE[r["n"]]) == len(r["abend"]), r["name"]


def test_zuordnungen_zeigen_auf_raeume_der_eigenen_station():
    for r in ROLES:
        for i, orte in enumerate(ABEND_ORTE[r["n"]]):
            if orte is None:
                continue
            assert orte, f"{r['name']} [{i}]: leere Liste statt None"
            for rid in orte:
                assert rid in RAEUME, f"{r['name']} [{i}]: unbekannter Raum {rid}"
                assert RAEUME[rid]["station"] == r["station"], f"{r['name']} [{i}]: {rid}"


def test_eintraege_ohne_ort_sind_genau_die_bekannten():
    ohne = {(n, i) for n, liste in ABEND_ORTE.items() for i, o in enumerate(liste) if o is None}
    assert ohne == OHNE_ORT


def test_jede_rolle_wohnt_in_genau_einem_raum():
    wohnt = Counter(n for r in RAEUME.values() for n in r["bewohner"])
    assert wohnt == Counter({r["n"]: 1 for r in ROLES})
    for rid, raum in RAEUME.items():
        for n in raum["bewohner"]:
            assert next(r for r in ROLES if r["n"] == n)["station"] == raum["station"], rid


def test_argus_eintraege_haben_raeume_auf_nordlicht():
    assert len(ARGUS_ORTE) == len(ARGUS)
    for i, orte in enumerate(ARGUS_ORTE):
        assert orte and all(RAEUME[rid]["station"] == NORDLICHT for rid in orte), ARGUS[i]
