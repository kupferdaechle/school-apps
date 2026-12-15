"""Variable Gruppengröße: Für jede Anzahl von 8 bis 25 ist der Fall lösbar."""
import pytest

import besetzung as b
from data import ARGUS, AUSSAGEN, BEOBACHTER, ROLES, UPD

ANZAHLEN = range(b.MIN, b.MAX + 1)
ANA = 3


def wissen(n):
    """Alles, was die Mitspielenden außer Ana nach ARGUS zusammentragen können."""
    teile = [" ".join(f"{z} {t}" for z, t in ARGUS)]
    for r in b.rollen(n):
        if r["n"] == ANA:
            continue
        teile += [r["public"], r["vahl"], r["weiss"], r["geheimnis"], " ".join(t for _z, t in r["abend"]),
                  b.update_text(r["n"], n)]
    teile += [a for nr in AUSSAGEN if (a := b.aussage(nr, n))]
    return "\n".join(teile)


# Hinweis → Textstück, das irgendwo bei den Mitspielenden (ohne Ana) stehen muss
KETTE = {
    "Anas Nachricht nach der Tat": "Hab ihn kurz eingesperrt",
    "Vahls Funkspruch aus dem Archiv": "Bin im Archiv, hol Brandts Kerne",
    "das „Klack“ um 22:41": "„Klack“",
    "Riegel um 22:44 schon zu": "Um 22:44 war der Riegel der Kühlkammer schon zu",
    "Ana auf dem Weg in den Labortrakt": "USB-Stick in der Hand",
    "rote Mütze am Schreibtisch": "roten Wollmütze",
    "Okafors Anordnung": "Nachts geht da keiner rein",
    "Treibstoff reicht 9 Tage": "Reichweite 9 Tage",
    "April-Vorfall": "40 Minuten in der Kühlkammer",
    "Vahls Herzleiden": "Herzrhythmusstörungen",
    "Klopfen um 23:06": "Klopfen",
    "Ana sollte nach Hause": "Ruiz fliegt mit dem nächsten Flug raus",
}


@pytest.mark.parametrize("n", ANZAHLEN)
def test_fall_ist_loesbar(n):
    text = wissen(n)
    fehlt = [was for was, stueck in KETTE.items() if stueck not in text]
    assert not fehlt, f"{n} Personen: es fehlt {fehlt}"


def test_kowalski_warnung_auch_ohne_kowalski():
    for n in ANZAHLEN:
        text = wissen(n)
        assert "Stromkreis C gewarnt" in text or "Stromkreis C darf niemals komplett abgeschaltet" in text


@pytest.mark.parametrize("n", ANZAHLEN)
def test_besetzung(n):
    rollen, beob = b.rollen(n), b.beobachter(n)
    assert len(rollen) + len(beob) == n
    assert [r["n"] for r in rollen] == list(range(1, len(rollen) + 1))
    assert ANA in [r["n"] for r in rollen]
    assert b.mit_kapfrost(n) == any(r["station"] == "Kap Frost" for r in rollen)
    assert len(beob) == max(0, n - 17)
    assert {r["n"] for r in b.fehlen(n)} | {r["n"] for r in rollen} == {r["n"] for r in ROLES}


@pytest.mark.parametrize("n", ANZAHLEN)
def test_jede_rolle_hat_ein_update(n):
    for r in b.rollen(n):
        text = b.update_text(r["n"], n)
        assert text and text == text.strip() and "  " not in text


def test_bausteine_gueltig():
    for nr, u in UPD.items():
        assert u["ziel"]
        for text, ab, bis in u["teile"]:
            assert text.strip()
            assert ab is None or b.MIN <= ab <= b.MAX
            assert bis is None or b.MIN <= bis <= b.MAX
            assert ab is None or bis is None or ab <= bis


def test_aussagen_nur_fuer_fehlende_nordlicht_rollen():
    for nr in AUSSAGEN:
        assert next(r for r in ROLES if r["n"] == nr)["station"] == "Nordlicht"
        assert b.aussage(nr, nr) is None and b.aussage(nr, nr - 1)
    # Wer fehlen kann, hat eine Aussage
    fehlbar = {r["n"] for n in ANZAHLEN for r in b.fehlen(n) if r["station"] == "Nordlicht"}
    assert fehlbar == set(AUSSAGEN)


def test_beobachter():
    assert [x["n"] for x in BEOBACHTER] == list(range(18, 26))
    for x in BEOBACHTER:
        assert x["thema"] and len(x["fragen"]) >= 3 and x["personen"]
        assert all(1 <= p <= 17 for p in x["personen"])
        assert x["station"] in ("Nordlicht", "Kap Frost")
    alle = [r["code"] for r in ROLES] + [x["code"] for x in BEOBACHTER]
    assert len(alle) == len(set(alle))


def test_spannen():
    assert b.spanne(8, 25) == "immer"
    assert b.spanne(13, 25) == "ab 13 Personen"
    assert b.spanne(8, 12) == "bei 8–12 Personen"
    assert b.spanne(9, 9) == "bei 9 Personen"
    assert b.spanne(10, 14) == "bei 10–14 Personen"
    # Varianten decken lückenlos alle Anzahlen ab, in denen die Rolle mitspielt
    for r in ROLES:
        v = b.update_varianten(r["n"])
        assert v[0][0] == max(b.MIN, r["n"]) and v[-1][1] == b.MAX
        assert all(a[1] + 1 == c[0] for a, c in zip(v, v[1:]))


def test_falsche_anzahl():
    for n in (7, 26, 0, "10", None, True, 10.0):
        with pytest.raises(ValueError):
            b.pruefe(n)
