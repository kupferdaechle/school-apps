"""Wer spielt bei wie vielen Personen mit? Für 8 bis 25 Mitspielende.

Die Rollen kommen in Nummernfolge dazu:
  8 Personen    N01–N08 (Station Nordlicht)
  9, 10         dazu N09 Dahl, N10 Torres
  11–17         dazu Kap Frost, K11 bis K17
  18–25         alle 17 Rollen und dazu Ethik-Beobachtung B1–B8 (Nummern 18–25)

Wer nicht mitspielt, gibt es in der Geschichte trotzdem. Seine wichtigen Hinweise
stecken dann in den ARGUS-Updates anderer Rollen (Bausteine in data.UPD), und
fehlende Nordlicht-Personen geben unter „Personen“ eine Aussage ab (data.AUSSAGEN).
"""
from data import AUSSAGEN, BEOB_AUFTRAG, BEOB_UPD, BEOB_UPD_ZIEL, BEOB_ZIEL, BEOBACHTER, ROLES, UPD

MIN, MAX = 8, 25
ROLLEN_MAX = len(ROLES)  # 17
KAPFROST_AB = min(r["n"] for r in ROLES if r["station"] == "Kap Frost")  # 11


def pruefe(n):
    if not isinstance(n, int) or isinstance(n, bool) or not MIN <= n <= MAX:
        raise ValueError(f"Anzahl muss zwischen {MIN} und {MAX} liegen")
    return n


def spielt(nr, n):
    """Ist Rolle oder Beobachtung Nummer nr bei n Mitspielenden besetzt?"""
    return nr <= pruefe(n)


def rollen(n):
    return [r for r in ROLES if spielt(r["n"], n)]


def beobachter(n):
    return [b for b in BEOBACHTER if spielt(b["n"], n)]


def fehlen(n):
    """Rollen, die es in der Geschichte gibt, die aber niemand spielt."""
    return [r for r in ROLES if not spielt(r["n"], n)]


def mit_kapfrost(n):
    return pruefe(n) >= KAPFROST_AB


def gilt(teil, n):
    _text, ab, bis = teil
    return (ab is None or n >= ab) and (bis is None or n <= bis)


def update_text(nr, n):
    """Text „Neu nur für dich“ der Rolle nr, wenn n Personen mitspielen."""
    pruefe(n)
    return "".join(t[0] for t in UPD[nr]["teile"] if gilt(t, n)).strip()


def update_varianten(nr):
    """[(von, bis, text)]: alle verschiedenen Update-Texte der Rolle nr über die Anzahlen, in denen sie mitspielt."""
    out = []
    for n in range(max(MIN, nr), MAX + 1):
        text = update_text(nr, n)
        if out and out[-1][2] == text:
            out[-1][1] = n
        else:
            out.append([n, n, text])
    return [tuple(v) for v in out]


def spanne(von, bis):
    if von == MIN and bis == MAX:
        return "immer"
    if bis == MAX:
        return f"ab {von} Personen"
    if von == bis:
        return f"bei {von} Personen"
    if von == MIN:
        return f"bei {MIN}–{bis} Personen" if bis > MIN else f"bei {MIN} Personen"
    return f"bei {von}–{bis} Personen"


def beob_kurz(b):
    return f"B{b['n'] - ROLLEN_MAX}"


def beob_platz(b):
    return b.get("platz") or ("im Außencamp Kap Frost" if b["station"] == "Kap Frost" else "bei Station Nordlicht")


def aussage(nr, n):
    """Aussage einer fehlenden Nordlicht-Person, sonst None."""
    return None if spielt(nr, n) else AUSSAGEN.get(nr)


def ueberblick(n):
    """Kurzer Text für Lehrkraft und Druck, z. B. „N01–N10, K11–K14“."""
    teile = []
    nord = [r["n"] for r in rollen(n) if r["station"] == "Nordlicht"]
    kap = [r["n"] for r in rollen(n) if r["station"] == "Kap Frost"]
    teile.append(f"N01–N{max(nord):02d}")
    if kap:
        teile.append(f"K{min(kap)}–K{max(kap)}" if len(kap) > 1 else f"K{kap[0]}")
    bb = beobachter(n)
    if bb:
        teile.append(f"B1–{beob_kurz(bb[-1])}" if len(bb) > 1 else "B1")
    return ", ".join(teile)


__all__ = ["MIN", "MAX", "KAPFROST_AB", "BEOB_AUFTRAG", "BEOB_UPD", "BEOB_UPD_ZIEL", "BEOB_ZIEL"]
