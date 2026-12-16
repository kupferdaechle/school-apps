"""Lehrkraft-Bereich (dist/lehrkraft/index.html).

Enthält die Lösung. Liegt ohne Zugangsschutz unter /lehrkraft/ (so gewünscht);
die Spielseite verlinkt nirgends hierher. Oben das Steuerpult: Es setzt den
Spielstand im Worker (src/worker.js, /api/stand), die Handys fragen ihn ab.
Minutenplan, Kartenverteilung und Diskussionsimpulse sind Vorschläge und
können hier frei angepasst werden; Rollen und Lösung kommen unverändert aus
data.py und LOESUNG.md.
"""
import html
import json
import re

import qrcode
import qrcode.image.svg

import besetzung
import build_plans
import laufwege
from data import BEOBACHTER, ROLES
from build_page import ERSATZ_WORT, FAVICON, SCHLUSS, SCHLUSS_BEOB, ersatzcode
from orte import RAEUME

DAUER = 90
SERVER_MIN = 35  # ARGUS freischalten (Knopf oben im Lehrkraft-Bereich)
FUNK = [20, 25, 30, 40, 45, 50, 55]  # Funkfenster: jeweils 1 Minute ab dieser Minute (nur mit Kap Frost)

# (von, bis, Phase, Was passiert)
ABLAUF = [
    (0, 5, "Einstieg",
     "Anzahl im Steuerpult einstellen. Nordlicht-Gruppe und Kap-Frost-Gruppe räumlich trennen "
     "(bis 10 Personen entfällt Kap Frost; die Ethik-Beobachtung ab 18 setzt sich zu ihrer Gruppe). "
     "Lagebericht der Leitstelle vorlesen (steht auch oben auf der Spielseite) und die Spielregeln kurz erklären."),
    (5, 15, "Rollen ziehen und lesen",
     "Rollenkarten für die eingestellte Anzahl verdeckt ziehen, QR-Seite nach oben (Liste unter Kartenverteilung), "
     "QR-Code scannen oder Code eintippen, Namensschild nehmen. "
     "Danach die Rollenkarten wieder einsammeln, damit niemand fremde Codes scannt. "
     "Rolle still lesen (ca. 7 Min.), Grundriss und Ermittlungsbogen austeilen."),
    (15, 35, "Runde 1: Befragung",
     "Freie Befragung in der Ich-Form, Ermittlungsbogen ausfüllen. "
     "Mit Kap Frost: Funkfenster in Min. 20, 25 und 30, jeweils 1 Minute (im Steuerpult öffnen und schließen)."),
    (35, 40, "ARGUS ist online",
     "Im Steuerpult „Neue Infos freischalten“ drücken: Alle Handys zeigen dann das ARGUS-Protokoll "
     "und die neuen Hinweise. Handys ohne Netz: Ersatzcode am Beamer zeigen (steht im Steuerpult). "
     "Alle lesen Protokoll und neue Hinweise."),
    (40, 60, "Runde 2: Befragung mit Protokoll",
     "Weiter ermitteln, jetzt mit dem ARGUS-Protokoll. "
     "Mit Kap Frost: Funkfenster in Min. 40, 45, 50 und 55, jeweils 1 Minute (im Steuerpult öffnen und schließen)."),
    (60, 65, "Schuldfrage aufschreiben",
     "Im Steuerpult „Spielende anzeigen“ drücken. Jede Person schreibt in ihrer Rolle auf: "
     "Wer trägt Schuld an Vahls Tod, wie viel, und warum? (Die Handys zeigen die Aufgabe oben in der Rolle.) "
     "Die Ethik-Beobachtung ergänzt ihren Beobachtungsbogen."),
    (65, 75, "Auflösung",
     "Kurze Abstimmung: Wer hat den Riegel vorgeschoben? Dann Auflösung mit dem Abschnitt „Lösung“ "
     "(Tatfenster und Laufwege, am besten mit dem Grundriss am Beamer)."),
    (75, 90, "Freie Diskussion",
     "Aus der Rolle aussteigen. Mitverantwortung besprechen (siehe Lösung) und die eigenen Schuldzettel vergleichen. "
     "Mit Ethik-Beobachtung: zuerst deren Beobachtungen hören."),
]

IMPULSE = [  # Vorschlag für die freie Diskussion
    "Ana wollte Vahl nur „kurz“ einsperren. Ist sie trotzdem schuld an seinem Tod?",
    "Larsen hat eine Anweisung befolgt, Okafor hat sie gegeben. Wer trägt mehr Verantwortung?",
    "Wielicki hat das Klopfen gehört und ist gegangen. Ist Nichtstun weniger schlimm als Tun?",
    "Vertuschen, fälschen, löschen, wegsehen: Welche „kleine“ Entscheidung hat am meisten zum Tod beigetragen?",
]

# Rollen kommen in Nummernfolge dazu (src/besetzung.py): N01–N08 immer, dann N09,
# N10, K11 … K17, ab 18 Ethik-Beobachtung. Je Rolle ab Nr. 9: was sie ins Spiel
# bringt und was passiert, wenn sie fehlt (die Bausteine in data.UPD sorgen dafür).
BEITRAG = {
    9: ("sieht Ana um 22:39 mit USB-Stick Richtung Labortrakt; falsche Fährte (Geld, Zigaretten)",
        "Seine Aussage steht für alle unter „Personen“; den Treibstoffbericht bekommt Haller."),
    10: ("Flurkamera, Vahls Mails zum April-Vorfall; sieht Brandt und Larsen um 22:35/22:36",
         "Ihre Aussage steht für alle unter „Personen“; Vahls April-Mails bekommt Haller."),
    11: ("Vahls letzter Funkspruch aus dem Archiv; wollte Co-Autor werden",
         "Den Funkspruch bekommt Brandt."),
    12: ("gelöschte Notrufe 22:47–22:58 und Brandts Funkgespräch; Mitverantwortung",
         "Die gelöschten Notrufe kommen nicht vor."),
    13: ("hat Anas Nachrichten (22:38 und 23:15), der stärkste Hinweis auf die Täterin",
         "Haller bekommt Anas Nachrichten im Klartext."),
    14: ("erklärt die Technik: Notknopf braucht Stromkreis C; Mitverantwortung (keine mechanische Öffnung)",
         "Okafor findet die Warnung samt Erklärung in ihrem Postfach."),
    15: ("April-Vorfall und Treibstoffbericht „9 Tage“; belastet Okafor",
         "Den April-Vorfall bekommt Torres, den Treibstoffbericht Dahl (fehlen die, bekommt beides Haller)."),
    16: ("Vahls Herzleiden 2021; ergänzt das gefälschte Attest von Sommer",
         "Sommers Update nennt eine Sanitäterin ohne Namen."),
    17: ("Außenkamera: Gestalt am Notausgang, rote Mütze um 22:50, Glimmen um 23:06",
         "Lindqvists Foto und Dahls Update decken die Kamera ab."),
}
BY_N = {r["n"]: r for r in ROLES}


def esc(s):
    return html.escape(str(s), quote=True)


def num(r):
    return ("N" if r["station"] == "Nordlicht" else "K") + f"{r['n']:02d}"


def qr_svg(data):
    img = qrcode.make(data, image_factory=qrcode.image.svg.SvgPathImage, box_size=10, border=2,
                      error_correction=qrcode.constants.ERROR_CORRECT_M)
    s = img.to_string(encoding="unicode")
    return s[s.index("<svg"):].replace("<svg ", '<svg class="qr" role="img" aria-label="QR-Code zur Spielseite" ', 1)


def md_to_html(md):
    """Kleiner Markdown-Umsetzer für LOESUNG.md: Überschriften, Absätze, Listen, Tabellen."""
    def inline(t):
        return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc(t))

    out, para, items, rows = [], [], [], []

    def flush():
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
            para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
            items.clear()
        if rows:
            head, *body = rows
            out.append('<div class="tablewrap"><table><thead><tr>' + "".join(f"<th>{inline(c)}</th>" for c in head)
                       + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
                       + "</tbody></table></div>")
            rows.clear()

    for line in md.splitlines():
        s = line.strip()
        m = re.match(r"^(#{1,6})\s+(.*)$", s)
        if not s:
            flush()
        elif m:
            flush()
            level = min(len(m.group(1)) + 2, 6)  # # → h3, ## → h4 (h1/h2 gehören der Seite)
            out.append(f"<h{level}>{inline(m.group(2))}</h{level}>")
        elif s.startswith("|"):
            if para or items:
                flush()
            cells = [c.strip() for c in s.strip("|").split("|")]
            if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                rows.append(cells)
        elif re.match(r"^[-*]\s+", s):
            if para or rows:
                flush()
            items.append(re.sub(r"^[-*]\s+", "", s))
        else:
            if items or rows:
                flush()
            para.append(s)
    flush()
    return "\n".join(out)


def seiten(pages_info, art_prefix, nummern):
    """Druckseiten einer Kartenart, auf denen die gewünschten Nummern stehen, plus übrige Karten darauf."""
    treffer, uebrig = [], []
    for i, (art, nums) in enumerate(pages_info, 1):
        if art.startswith(art_prefix) and set(nums) & set(nummern):
            treffer.append(i)
            uebrig += [n for n in nums if n and n not in nummern and n not in uebrig]
    return treffer, uebrig


def seitentext(liste):
    if not liste:
        return "–"
    gruppen, start = [], liste[0]
    for a, b in zip(liste, liste[1:] + [None]):
        if b != a + 1:
            gruppen.append(f"{start}" if start == a else f"{start}–{a}")
            start = b
    return "S. " + ", ".join(gruppen)


def seite_von(pages_info, art_prefix):
    return [i for i, (art, _n) in enumerate(pages_info, 1) if art.startswith(art_prefix)]


def kurz(nr):
    """Kartennummer wie auf dem Ausdruck: N01 … N10, K11 … K17, B1 … B8."""
    if nr > besetzung.ROLLEN_MAX:
        return f"B{nr - besetzung.ROLLEN_MAX}"
    return num(BY_N[nr])


def beob_namen(b):
    return ", ".join(BY_N[p]["name"].split()[-1] for p in b["personen"])


def besetzung_tabelle():
    """Alle Plätze von 1 bis 25: wer dazukommt und was die Rolle bringt (data-nr für das Ausgrauen per JS)."""
    rows = ("<tr data-nr='1'><td class='nw'>1–8</td><td class='nw'><b>N01–N08</b></td><td>"
            + esc(", ".join(BY_N[n]["name"] for n in range(1, 9)))
            + "</td><td>Immer dabei. Ana Ruiz (N03) ist die Täterin und muss vergeben werden.</td></tr>")
    for nr in range(9, besetzung.ROLLEN_MAX + 1):
        r, (was, fehlt) = BY_N[nr], BEITRAG[nr]
        rows += (f"<tr data-nr='{nr}'><td class='nw'>{nr}</td><td class='nw'><b>{num(r)}</b></td>"
                 f"<td>{esc(r['name'])}<br><small>{esc(r['job'])}</small></td>"
                 f"<td>{esc(was)}<br><small class='fehlt'>Fehlt die Rolle: {esc(fehlt)}</small></td></tr>")
    for b in BEOBACHTER:
        rows += (f"<tr data-nr='{b['n']}'><td class='nw'>{b['n']}</td><td class='nw'><b>{besetzung.beob_kurz(b)}</b></td>"
                 f"<td>Ethik-Beobachtung<br><small>{esc(b['thema'])}</small></td>"
                 f"<td>Beobachtet {esc(beob_namen(b))}, sitzt {esc(besetzung.beob_platz(b))}. Spielt keine Figur.</td></tr>")
    return rows


def hinweise(n):
    """Was die Lehrkraft bei dieser Gruppengröße wissen muss."""
    out = []
    fehlen_n = [r["name"] for r in besetzung.fehlen(n) if r["station"] == "Nordlicht"]
    if fehlen_n:
        out.append(f"{' und '.join(fehlen_n)} {'spielt' if len(fehlen_n) == 1 else 'spielen'} nicht mit. "
                   "Die Personen gibt es trotzdem: Ihre Aussagen stehen auf der Spielseite unter „Personen“.")
    if not besetzung.mit_kapfrost(n):
        out.append("Ohne Kap Frost, also ohne Funkfenster. Die Spieluhr lässt sie weg.")
    else:
        k = len([r for r in besetzung.rollen(n) if r["station"] == "Kap Frost"])
        if k <= 2:
            out.append(f"Kap Frost hat nur {k} {'Rolle' if k == 1 else 'Rollen'}: am besten als Funkstelle an den Rand "
                       "des Raums setzen. Sie sprechen nur in den Funkfenstern mit Nordlicht.")
        else:
            out.append(f"Kap Frost hat {k} Rollen: eigene Gruppe in einem anderen Raum oder einer Ecke, "
                       "Kontakt nur in den Funkfenstern.")
    bb = besetzung.beobachter(n)
    if bb:
        out.append(f"{len(bb)} Ethik-{'Beobachtung' if len(bb) == 1 else 'Beobachtungen'} ({besetzung.ueberblick(n).split(', ')[-1]}): "
                   "spielen keine Figur, hören zu und schreiben auf dem Beobachtungsbogen mit. In der Diskussion stellen sie vor.")
    out.append(f"Ersatzcode für Handys ohne Netz: {ersatzcode(n)}")
    return out


def material(n, pages_info, karten_info):
    """Tabellenzeilen: welche Druckseiten bei n Mitspielenden gebraucht werden
    (Rollenkarten aus ihrem eigenen PDF, alles andere aus dem Druck-PDF)."""
    def zeile(was, s, extra=""):
        return f"<tr><td>{was}</td><td class='nw'>{s}</td><td>{extra}</td></tr>"

    kf, bb = besetzung.mit_kapfrost(n), besetzung.beobachter(n)
    nummern = [kurz(r["n"]) for r in besetzung.rollen(n)] + [besetzung.beob_kurz(b) for b in bb]
    rk, rk_rest = seiten(karten_info, "Rollenkarten", nummern)
    ns, ns_rest = seiten(pages_info, "Namensschilder", nummern)
    rows = [
        zeile(f"Rollenkarten {besetzung.ueberblick(n)}", seitentext(rk),
              "Rollenkarten-PDF, beidseitig" + (f"; {', '.join(rk_rest)} beiseitelegen" if rk_rest else "")),
        zeile("Namensschilder", seitentext(ns), f"{', '.join(ns_rest)} nicht ausschneiden" if ns_rest else ""),
        zeile("Grundriss Station Nordlicht", seitentext(seite_von(pages_info, "Grundriss Station")),
              "für jede Nordlicht-Kleingruppe" + (" + 1× Kap Frost" if kf else "")),
    ]
    if kf:
        rows.append(zeile("Grundriss Außencamp Kap Frost", seitentext(seite_von(pages_info, "Grundriss Außencamp")),
                          "Kap-Frost-Gruppe"))
    rows.append(zeile("Ermittlungsbogen", seitentext(seite_von(pages_info, "Ermittlungsbogen")),
                      "für jede Nordlicht-Kleingruppe"))
    if bb:
        rows.append(zeile("Beobachtungsbogen", seitentext(seite_von(pages_info, "Beobachtungsbogen")),
                          f"{len(bb)}× (einer je Beobachtung)"))
    return "".join(rows)


def verteilung(pages_info, karten_info):
    """Je Anzahl 8–25: Materialzeilen, Hinweise und Kurzinfo für Steuerpult und Kartenverteilung."""
    out = {}
    for n in range(besetzung.MIN, besetzung.MAX + 1):
        fehlen = besetzung.fehlen(n)
        nord = [r["name"].split()[-1] for r in fehlen if r["station"] == "Nordlicht"]
        kap = [r for r in fehlen if r["station"] != "Nordlicht"]
        # Ganz Kap Frost fehlt: steht schon als „ohne Kap Frost“ da. Sonst die fehlenden Kap-Frost-Karten nennen.
        if kap and besetzung.mit_kapfrost(n):
            nord.append(kap[0]["name"].split()[-1] if len(kap) == 1 else f"{num(kap[0])}–{num(kap[-1])}")
        out[n] = dict(mat=material(n, pages_info, karten_info), hin=hinweise(n), kurz=besetzung.ueberblick(n),
                      kf=besetzung.mit_kapfrost(n), ersatz=ersatzcode(n), fehlen=", ".join(nord))
    return out


def codes_table(base_url):
    def link(c):
        return f'<a href="{esc(base_url)}#{esc(c)}" target="_blank" rel="noopener"><code>{esc(c)}</code></a>'
    rows = ""
    for r in ROLES:
        rows += (f"<tr><td class='nw'>{num(r)}</td><td>{esc(r['name'])}<br><small>{esc(r['job'])}</small></td>"
                 f"<td>{link(r['code'])}</td><td class='nw'>ab {max(r['n'], besetzung.MIN)}</td></tr>")
    for b in BEOBACHTER:
        rows += (f"<tr><td class='nw'>{besetzung.beob_kurz(b)}</td><td>Ethik-Beobachtung<br><small>{esc(b['thema'])}</small></td>"
                 f"<td>{link(b['code'])}</td><td class='nw'>ab {b['n']}</td></tr>")
    return rows


def empfaenger():
    """Auswahl für Nachrichten: alle, je Station, jede Rolle (Wert = Rollennummer)."""
    out = ('<option value="alle">Alle</option><option value="nordlicht">Alle in Station Nordlicht</option>'
           '<option value="kapfrost">Alle im Außencamp Kap Frost</option>'
           '<option value="beobachter">Alle in der Ethik-Beobachtung</option>')
    for station in ("Nordlicht", "Kap Frost"):
        out += f'<optgroup label="{esc(station)}">'
        out += "".join(f'<option value="{r["n"]}">{num(r)} · {esc(r["name"])}</option>'
                       for r in ROLES if r["station"] == station)
        out += "</optgroup>"
    out += '<optgroup label="Ethik-Beobachtung">'
    out += "".join(f'<option value="{b["n"]}">{besetzung.beob_kurz(b)} · {esc(b["thema"])}</option>' for b in BEOBACHTER)
    return out + "</optgroup>"


def loesung_laufwege(loesung_md):
    """Zeilen der Tabelle „Laufwege“ aus LOESUNG.md als [von, bis, text] (Zeitpunkt: von = bis)."""
    out, drin = [], False
    for line in loesung_md.splitlines():
        if line.startswith("## "):
            drin = line.strip() == "## Laufwege"
            continue
        m = re.match(r"^\|\s*(\d\d:\d\d)(?:–(\d\d:\d\d))?\s*\|\s*(.+?)\s*\|\s*$", line)
        if drin and m:
            out.append([m.group(1), m.group(2) or m.group(1), m.group(3)])
    return out


def zeitschieber(loesung_md):
    """Daten für den Zeitschieber (laufwege.py) und die beiden Pläne."""
    personen = [dict(id="vahl", name=laufwege.VAHL["name"], kurz="Va", station=laufwege.VAHL["station"],
                     wege=laufwege.LAUFWEGE["vahl"])]
    for r in ROLES:
        nach = r["name"].split()[-1]
        personen.append(dict(id=str(r["n"]), name=r["name"], kurz=nach[:2], station=r["station"],
                             wege=laufwege.LAUFWEGE[r["n"]]))
    kurz = [p["kurz"] for p in personen]
    assert len(set(kurz)) == len(kurz), "Kürzel doppelt"
    for p in personen:
        p["wege"] = [[von, bis, raum, nahe, sicher] for von, bis, raum, nahe, sicher, _q in p["wege"]]
    daten = dict(von=laufwege.VON, bis=laufwege.BIS, riegel=laufwege.RIEGEL, momente=laufwege.MOMENTE,
                 personen=personen, raeume={k: v["name"] for k, v in RAEUME.items()},
                 ereignisse=loesung_laufwege(loesung_md))
    plans = build_plans.build()
    svg = {k: plans[k].replace("<svg ", f'<svg role="img" aria-label="Zeitschieber {t}" ', 1)
           for k, t in (("nordlicht", "Station Nordlicht"), ("kapfrost", "Kap Frost"))}
    return daten, svg


def build(base_url, loesung_md, pages_info, pdf_name, pdf_kb, plan_files, qr_zip, qr_csv, notfall, karten):
    """notfall: (Dateiname, Seitenzahl, KB) der Notfallmappe; karten: (Dateiname, Seiteninfo, KB) der Rollenkarten."""
    ablauf_rows = "".join(
        f"<tr><td class='nw'>{a}–{b}</td><td><b>{esc(t)}</b><br>{esc(d)}"
        + ("<ul class='imp'>" + "".join(f"<li>{esc(q)}</li>" for q in IMPULSE) + "</ul>" if t == "Freie Diskussion" else "")
        + "</td></tr>"
        for a, b, t, d in ABLAUF)
    vt = verteilung(pages_info, karten[1])
    zs_daten, zs_svg = zeitschieber(loesung_md)
    plan = dict(dauer=DAUER, server=SERVER_MIN, funk=FUNK,
                phasen=[dict(von=a, bis=b, titel=t) for a, b, t, _ in ABLAUF])
    plans_html = "".join(
        f'<figure><a href="{esc(f)}" download><img src="{esc(f)}" alt="{esc(t)}"></a>'
        f'<figcaption><a href="{esc(f)}" download>{esc(t)} (SVG)</a></figcaption></figure>'
        for f, t in plan_files)
    repl = {
        "%%BASE_URL%%": esc(base_url),
        "%%FAVICON%%": FAVICON,
        "%%QR%%": qr_svg(base_url),
        "%%PDF%%": esc(pdf_name),
        "%%QR_ZIP%%": esc(qr_zip),
        "%%QR_CSV%%": esc(qr_csv),
        "%%PDF_INFO%%": f"{len(pages_info)} Seiten A4, {pdf_kb} KB",
        "%%NOTFALL%%": esc(notfall[0]),
        "%%KARTEN%%": esc(karten[0]),
        "%%KARTEN_INFO%%": f"{len(karten[1])} Seiten A4, {karten[2]} KB",
        "%%NOTFALL_INFO%%": f"{notfall[1]} Seiten A4, {notfall[2]} KB",
        "%%PLANS%%": plans_html,
        "%%ABLAUF%%": ablauf_rows,
        "%%BESETZUNG%%": besetzung_tabelle(),
        "%%VT_JSON%%": json.dumps(vt, ensure_ascii=False).replace("</", "<\\/"),
        "%%MIN%%": str(besetzung.MIN),
        "%%MAX%%": str(besetzung.MAX),
        "%%SCHLUSS_BEOB%%": esc(SCHLUSS_BEOB),
        "%%LOESUNG%%": md_to_html(loesung_md),
        "%%CODES%%": codes_table(base_url),
        "%%PLAN_JSON%%": json.dumps(plan, ensure_ascii=False),
        "%%FUNK_TEXT%%": ", ".join(str(m) for m in FUNK),
        "%%EMPF%%": empfaenger(),
        "%%ERSATZ_WORT%%": esc(ERSATZ_WORT),
        "%%SCHLUSS%%": esc(SCHLUSS),
        "%%ZS_JSON%%": json.dumps(zs_daten, ensure_ascii=False).replace("</", "<\\/"),
        "%%ZS_N%%": zs_svg["nordlicht"],
        "%%ZS_K%%": zs_svg["kapfrost"],
        "%%NAMEN%%": json.dumps({**{str(r["n"]): f'{num(r)} · {r["name"]}' for r in ROLES},
                                 **{str(b["n"]): f'{besetzung.beob_kurz(b)} · Beobachtung' for b in BEOBACHTER}},
                                ensure_ascii=False),
    }
    out = TEMPLATE
    for k, v in repl.items():
        out = out.replace(k, v)
    assert "%%" not in out, "Platzhalter vergessen"
    return out


TEMPLATE = r"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Station Nordlicht · Spielleitung</title>
<link rel="icon" href="%%FAVICON%%">
<style>
@font-face{font-family:"Barlow";font-weight:400;font-display:swap;src:url(../fonts/barlow-400.woff2) format("woff2")}
@font-face{font-family:"Barlow";font-weight:600;font-display:swap;src:url(../fonts/barlow-600.woff2) format("woff2")}
@font-face{font-family:"Barlow Condensed";font-weight:700;font-display:swap;src:url(../fonts/barlow-condensed-700.woff2) format("woff2")}
@font-face{font-family:"IBM Plex Mono";font-weight:500;font-display:swap;src:url(../fonts/ibm-plex-mono-500.woff2) format("woff2")}
:root{--bg:#f4f8fb;--card:#fff;--ink:#0b1d2e;--mute:#3a5a72;--line:#c9dce8;--dark:#07131f;--aur:#1f9e75;--aurl:#5fe0b0;--sig:#c4501e}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Barlow,system-ui,sans-serif}
h1,h2,h3,h4{font-family:"Barlow Condensed",Barlow,sans-serif;line-height:1.1;margin:0 0 .4em}
h1{font-size:clamp(30px,6vw,44px)}h2{font-size:28px;margin-top:6px}h3{font-size:22px;margin-top:1.2em}h4{font-size:19px;margin-top:1.1em}
header.top{background:var(--dark);color:#e8f1f7;padding:18px 18px 14px}
header.top .w,main{max-width:980px;margin:0 auto}
header.top p{margin:.2em 0 0;color:#bfe3f2}
.lock{display:inline-block;background:#ff7a3d;color:#20100a;font-weight:600;border-radius:999px;padding:1px 10px;font-size:13px;margin-bottom:6px}
nav{position:sticky;top:0;z-index:5;background:var(--dark);border-top:1px solid #21405a}
nav .w{max-width:980px;margin:0 auto;display:flex;gap:4px;overflow-x:auto;padding:6px 12px}
nav a{color:#e8f1f7;text-decoration:none;padding:6px 10px;border-radius:6px;white-space:nowrap;font-weight:600}
nav a:hover,nav a:focus-visible{background:#163049}
main{padding:10px 18px 60px}
section{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px;margin:18px 0;scroll-margin-top:56px}
a{color:#0d6b8f}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px;align-items:start}
.btn{display:inline-block;background:var(--dark);color:#fff;text-decoration:none;font-weight:600;padding:10px 16px;border-radius:8px;border:0;font:inherit;font-weight:600;cursor:pointer;min-height:44px}
.btn.alt{background:#e3eef5;color:var(--ink)}
.qr{width:180px;height:180px;display:block;background:#fff}
figure{margin:0}figure img{width:100%;border:1px solid var(--line);border-radius:8px;background:#fff}
figcaption{font-size:14px;margin-top:4px}
.tablewrap{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{border-bottom:1px solid var(--line);padding:7px 8px;text-align:left;vertical-align:top}
th{background:#e3eef5;font-weight:600}
td.nw,.nw{white-space:nowrap}
code{font-family:"IBM Plex Mono",monospace;font-size:14px}
small{color:var(--mute)}
.note{background:#fff7e8;border-left:4px solid #e0a030;padding:8px 12px;border-radius:4px;margin:10px 0}
.imp{margin:.4em 0 0;padding-left:20px}
/* Spieluhr */
#uhr{background:var(--dark);color:#e8f1f7;border-color:#21405a}
#uhr h2{color:#fff}
.clock{font-family:"IBM Plex Mono",monospace;font-weight:500;font-size:clamp(56px,14vw,120px);line-height:1;letter-spacing:.02em}
.phase{font-size:clamp(20px,3.6vw,30px);font-family:"Barlow Condensed",sans-serif;font-weight:700;margin:.2em 0}
.funk{margin:12px 0;padding:14px 16px;border-radius:10px;font-weight:600;font-size:clamp(18px,3vw,26px);background:#0e2235;color:#bfe3f2}
.funk.on{background:var(--aurl);color:#04211a;animation:pulse 1s ease-in-out infinite alternate}
.funk.srv{background:#ff7a3d;color:#20100a}
@keyframes pulse{to{filter:brightness(1.12)}}
.bar{position:relative;height:14px;background:#0e2235;border-radius:7px;margin:14px 0 6px;overflow:hidden}
.bar i{position:absolute;top:0;bottom:0;background:#2b5a7a}
.bar .f{background:var(--aurl)}.bar .s{background:#ff7a3d}
.bar b{position:absolute;top:0;bottom:0;left:0;background:rgba(255,255,255,.28)}
.ctl{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.ctl .btn{background:#163049}.ctl .btn.go{background:var(--aurl);color:#04211a}
.ctl label{display:flex;align-items:center;gap:6px;padding:0 6px}
#uhr:fullscreen{padding:5vh 6vw;border-radius:0;overflow:auto}
@media (prefers-reduced-motion:reduce){.funk.on{animation:none}}
/* Freischalten */
#live{border:2px solid var(--aur)}
.wahl{border:0;padding:0;margin:10px 0;display:flex;flex-wrap:wrap;gap:8px 12px}
.wahl legend{font-weight:600;margin-bottom:6px;padding:0}
.wahl label{display:flex;align-items:center;gap:8px;padding:8px 14px;border:1px solid var(--line);border-radius:8px;cursor:pointer;min-height:44px}
.wahl input{width:20px;height:20px;margin:0}
.btn.big{background:var(--aur);font-size:20px;padding:14px 24px}
.btn:disabled{opacity:.5;cursor:not-allowed}
.lvst{font-weight:600;padding:10px 12px;border-radius:8px;background:#e3eef5}
.lvst.an{background:#dff7ee;color:#0b5a40}
.lvst.aus{background:#fde8df;color:#8a2c0b}
.anz{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:6px 0 10px}
.anz input{width:4.2em;font:600 26px/1 Barlow,sans-serif;text-align:center;padding:8px 4px;border:1px solid var(--line);border-radius:8px;min-height:48px}
.anz .btn.alt{min-width:48px;font-size:22px;padding:6px 12px}
.anz.klein input{font-size:20px;min-height:44px}
.anz.klein label{font-weight:600;margin-right:4px}
.anz-info{margin:0 0 10px;color:var(--mute)}
.hin{margin:10px 0 14px;padding-left:1.2em}.hin li{margin:4px 0}
table.bes tr.aus td{color:#9fb6c8}table.bes tr.aus b{color:#9fb6c8}
table.bes .fehlt{color:var(--mute)}
@media (max-width:640px){
 .anz.klein label{flex-basis:100%}
 table.bes thead{display:none}
 table.bes tr{display:grid;grid-template-columns:3.4em 5.2em 1fr;border-bottom:1px solid var(--line)}
 table.bes td{border:0}
 table.bes td:nth-child(4){grid-column:1/-1;padding-top:0}
}
.pult{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px;margin:14px 0}
.pult>div{border:1px solid var(--line);border-radius:10px;padding:14px}
.pult h3{margin-top:0}
.pult p{margin:.5em 0}
.zst{font-weight:600;padding:8px 10px;border-radius:8px;background:#e3eef5}
.zst.an{background:#dff7ee;color:#0b5a40}
.btn.an{background:#8a2c0b}
.btn.puls{animation:knopf 1s ease-in-out infinite alternate;outline:3px solid #ff7a3d;outline-offset:2px}
@keyframes knopf{to{filter:brightness(1.25)}}
@media (prefers-reduced-motion:reduce){.btn.puls{animation:none}}
.tip{background:#fff7e8;border-left:4px solid #e0a030;padding:6px 10px;border-radius:4px}
.pult select,.pult textarea{width:100%;font:inherit;padding:8px;border:1px solid var(--line);border-radius:8px;background:#fff;color:var(--ink)}
.pult textarea{min-height:90px;resize:vertical}
.pult label{display:block;font-weight:600;margin:.5em 0 .2em}
.mlist{list-style:none;padding:0;margin:10px 0 0;max-height:320px;overflow:auto}
.mlist li{border-top:1px solid var(--line);padding:8px 0;display:flex;gap:10px;align-items:flex-start}
.mlist li>div{flex:1}
.mlist p{margin:2px 0 0;white-space:pre-line}
.mlist button{flex:none;background:#e3eef5;border:0;border-radius:6px;padding:6px 10px;cursor:pointer;font:inherit;min-height:36px}
.ersatz code{font-size:18px;background:#e3eef5;padding:1px 6px;border-radius:4px}
/* Zeitschieber */
.zs{border:2px solid var(--ink);border-radius:12px;padding:16px;margin:0 0 18px;background:#fff}
.zs:fullscreen{overflow:auto;padding:3vh 3vw;border:0;border-radius:0}
.zs-top{display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px}
.zs-uhr{font:500 clamp(40px,7vw,64px)/1 "IBM Plex Mono",monospace;min-width:4.2ch}
.zs-seg{display:flex;border:1px solid var(--line);border-radius:8px;overflow:hidden}
.zs-seg button{border:0;background:#fff;font:inherit;font-weight:600;padding:8px 12px;cursor:pointer;min-height:44px}
.zs-seg button[aria-pressed="true"]{background:var(--dark);color:#fff}
#zs-r{width:100%;margin:16px 0 4px;accent-color:#c4501e;height:28px}
.zs-mom{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0 12px}
.zs-mom button{border:1px solid var(--line);background:#f4f8fb;border-radius:999px;padding:4px 12px;font:inherit;font-size:15px;cursor:pointer;min-height:36px}
.zs-mom button.riegel{background:#c4501e;color:#fff;border-color:#c4501e;font-weight:600}
.zs-mom button[aria-current="true"]{outline:3px solid var(--ink);outline-offset:1px}
.zs-plan svg{width:100%;height:auto;display:block;border:1px solid var(--line);border-radius:8px}
.zs .pt{transition:transform .6s ease}
.zs .pt circle{fill:#0b1d2e;stroke:#fff;stroke-width:2}
.zs .pt text{fill:#fff;font:600 13px Barlow,sans-serif;text-anchor:middle;pointer-events:none}
.zs .pt.vahl circle{fill:#fff;stroke:#0b1d2e;stroke-width:3}.zs .pt.vahl text{fill:#0b1d2e}
.zs .pt.ana circle{fill:#c4501e}
.zs .pt.vage{opacity:.45}.zs .pt.vage circle{stroke-dasharray:4 3}
.zs .zs-riegel rect{fill:#c4501e;stroke:#fff;stroke-width:1.5}.zs .zs-riegel text{fill:#fff;font:700 12px Barlow,sans-serif;text-anchor:middle}
.zs-was{min-height:3.2em;margin:12px 0 8px;font-size:18px}
.zs-was p{margin:.2em 0}.zs-was b{font-family:"IBM Plex Mono",monospace;font-weight:500;margin-right:6px}
.zs-wer{columns:2 260px;column-gap:24px;font-size:15px;margin:0;padding:0;list-style:none}
.zs-wer li{break-inside:avoid;padding:2px 0}
.zs-wer .k{display:inline-block;min-width:2.2em;font-weight:600}
.zs-wer .vage{color:var(--mute);font-style:italic}
@media (prefers-reduced-motion:reduce){.zs .pt{transition:none}}
@media print{nav,#uhr,.btn{display:none}section{break-inside:avoid;border:0;padding:0}body{background:#fff}}
</style></head><body>
<header class="top"><div class="w"><span class="lock">Nur für Lehrkräfte</span>
<h1>Station Nordlicht · Spielleitung</h1>
<p>Krimi-Rollenspiel „Tod im Eis“ · Ethik Oberstufe · Doppelstunde · 8 bis 25 Personen</p></div></header>
<nav aria-label="Abschnitte"><div class="w"><a href="#live">Steuerpult</a><a href="#uhr">Spieluhr</a><a href="#material">Material</a><a href="#ablauf">Ablauf</a><a href="#verteilung">Kartenverteilung</a><a href="#loesung">Lösung</a><a href="#codes">Codes</a></div></nav>
<main>

<section id="live"><h2>Steuerpult</h2>
<p>Alles hier erscheint nach wenigen Sekunden auf den Handys mit geöffneter Rolle (sie fragen alle 5 Sekunden nach). Nichts passiert automatisch: Die Spieluhr darunter erinnert nur.</p>
<div class="pult">
<div id="k-anzahl"><h3>Wie viele spielen mit?</h3>
<div class="anz"><button type="button" class="btn alt" id="anz-minus" aria-label="eine Person weniger">−</button>
<input id="anz" type="number" inputmode="numeric" min="%%MIN%%" max="%%MAX%%" aria-label="Anzahl der Mitspielenden">
<button type="button" class="btn alt" id="anz-plus" aria-label="eine Person mehr">+</button>
<button type="button" class="btn" id="anz-go" disabled>Übernehmen</button></div>
<p class="anz-info" id="anz-info" aria-live="polite"></p>
<p class="lvst" id="anz-st" role="status" aria-live="polite">Verbinde mit dem Server …</p>
<p><small>Vor dem Austeilen einstellen. Die Handys zeigen dann, wer heute nicht mitspielt, und bekommen später die passenden ARGUS-Texte.</small></p>
</div>
<div id="k-argus"><h3>ARGUS freischalten</h3>
<p><button class="btn big" id="lv-go" disabled>Neue Infos freischalten</button></p>
<p class="lvst" id="lv-st" role="status" aria-live="polite">Verbinde mit dem Server …</p>
<p><button class="btn alt" id="argus-weg" hidden>Freischaltung zurücknehmen</button></p>
<p class="ersatz"><b>Handy ohne Netz?</b> Ersatzcode am Beamer zeigen: <code id="ersatz">%%ERSATZ_WORT%%-…</code> (die Zahl ist die Anzahl der Mitspielenden). Wer seine Rolle schon geöffnet hat, tippt ihn unter „Lage“ ein.</p>
</div>
<div id="k-funk"><h3>Funkfenster</h3>
<p>Nur im Spiel mit Kap Frost. Solange es offen ist, zeigen alle Handys oben „Funkfenster offen“.</p>
<p><button class="btn big" id="funk-go" disabled>Funkfenster öffnen</button></p>
<p class="zst" id="funk-st" role="status" aria-live="polite">Funk ist geschlossen.</p>
<p class="tip" id="funk-tip" hidden></p>
</div>
<div id="k-msg"><h3>Nachricht schicken</h3>
<label for="msg-an">An</label><select id="msg-an">%%EMPF%%</select>
<label for="msg-text">Text</label><textarea id="msg-text" maxlength="500" placeholder="z. B. Die Leitstelle fragt: Wer war gestern um 22:40 im Labortrakt?"></textarea>
<p><button class="btn" id="msg-go" disabled>Senden</button> <small id="msg-z"></small></p>
<ul class="mlist" id="msg-list" aria-live="polite"></ul>
</div>
<div id="k-ende"><h3>Spielende</h3>
<p>Alle Handys zeigen oben in der Rolle: „%%SCHLUSS%%“<br><small>Die Ethik-Beobachtung sieht: „%%SCHLUSS_BEOB%%“</small></p>
<p><button class="btn big" id="ende-go" disabled>Spielende anzeigen</button></p>
<p class="zst" id="ende-st" role="status" aria-live="polite">Das Spiel läuft.</p>
</div>
</div>
<p><button class="btn alt" id="lv-reset" disabled>Alles zurücksetzen für die nächste Runde</button></p>
<p><small>Vor jeder Stunde zurücksetzen: Anzahl offen, ARGUS offline, Funk zu, kein Spielende, alle Nachrichten gelöscht.</small></p>
</section>

<section id="uhr" aria-label="Spieluhr"><h2>Spieluhr</h2>
<div class="clock" id="clk">00:00</div>
<div class="phase" id="ph">Noch nicht gestartet</div>
<div class="funk" id="fk" role="status" aria-live="polite">Start drücken, sobald die Stunde beginnt.</div>
<div class="bar" id="bar" aria-hidden="true"><b id="prog"></b></div>
<div class="ctl">
<button class="btn go" id="go">Start</button>
<button class="btn" id="minus">−1 Min.</button><button class="btn" id="plus">+1 Min.</button>
<button class="btn" id="reset">Zurücksetzen</button>
<button class="btn" id="full">Vollbild</button>
<label><input type="checkbox" id="kf" checked> mit Kap Frost (Funkfenster) <small id="kf-hint"></small></label>
<label><input type="checkbox" id="snd" checked> Signalton</label>
</div>
</section>

<section id="material"><h2>Material</h2>
<div class="grid">
<div><h3 style="margin-top:0">Rollenkarten mit QR-Code</h3>
<p>25 Karten (17 Rollen, 8 Ethik-Beobachtungen). Vorne QR-Code und Code, hinten Name, Beruf und ab wie vielen Personen die Karte mitspielt.<br><small>%%KARTEN_INFO%%</small></p>
<p><a class="btn" href="%%KARTEN%%" download>Rollenkarten herunterladen</a></p>
<p><small>Beidseitig in Farbe drucken, an der langen Kante wenden (die übliche Einstellung), tatsächliche Größe. An den gestrichelten Linien der QR-Seite schneiden. Beim Ziehen liegt die Namensseite unten.</small></p></div>
<div><h3 style="margin-top:0">Druck-PDF</h3>
<p>Namensschilder, Grundrisse, Ermittlungsbogen und Beobachtungsbogen.<br><small>%%PDF_INFO%%</small></p>
<p><a class="btn" href="%%PDF%%" download>Druck-PDF herunterladen</a></p>
<p><small>Einseitig in Farbe drucken, Namensschilder an den gestrichelten Linien schneiden.</small></p></div>
<div><h3 style="margin-top:0">Notfallmappe</h3>
<p>Falls Handys oder Netz ausfallen: alle Rollenblätter im Volltext, Aussagen, Beobachtungsaufträge, Lagebericht, ARGUS-Protokoll und die Update-Zettel für jede Gruppengröße.<br><small>%%NOTFALL_INFO%%</small></p>
<p><a class="btn alt" href="%%NOTFALL%%" download>Notfallmappe herunterladen</a></p>
<p><small>Einmal drucken und mitnehmen. Auf dem Deckblatt steht, was in welchem Fall hilft.</small></p></div>
<div><h3 style="margin-top:0">QR-Codes der Rollen</h3>
<p>Die 25 festen QR-Codes (17 Rollen, 8 Ethik-Beobachtungen) einzeln als SVG-Dateien, dazu eine Liste mit Rolle, Code und Link (CSV für Excel).</p>
<p><a class="btn" href="%%QR_ZIP%%" download>QR-Codes als ZIP</a></p>
<p><small><a href="%%QR_CSV%%" download>Nur die Liste (CSV)</a></small></p></div>
<div><h3 style="margin-top:0">Spielseite für alle</h3>
<p><a href="%%BASE_URL%%" target="_blank" rel="noopener">%%BASE_URL%%</a></p>
%%QR%%
<p><small>Tipp: Zu Beginn alle die Seite einmal im WLAN öffnen lassen. Danach funktioniert sie auch ohne Netz.</small></p></div>
</div>
<h3>Grundrisse</h3>
<div class="grid">%%PLANS%%</div>
</section>

<section id="ablauf"><h2>Ablauf · 90 Minuten</h2>
<p><small>Vorschlag, frei anpassbar. Minuten ab Stundenbeginn; die Spieluhr unten folgt genau diesem Plan.</small></p>
<div class="tablewrap"><table><thead><tr><th>Min.</th><th>Phase</th></tr></thead><tbody>%%ABLAUF%%</tbody></table></div>
<p class="note"><b>Funkfenster</b> (nur im Spiel mit Kap Frost): in Minute %%FUNK_TEXT%%, jeweils 1 Minute. Nur dann dürfen Nordlicht und Kap Frost miteinander sprechen, z. B. je eine Person pro Station an einer „Funkstelle“ zwischen den Gruppen.</p>
</section>

<section id="verteilung"><h2>Kartenverteilung</h2>
<div class="anz klein"><label for="vt-n">Für wie viele planen?</label>
<button type="button" class="btn alt" id="vt-minus" aria-label="eine Person weniger">−</button>
<input id="vt-n" type="number" inputmode="numeric" min="%%MIN%%" max="%%MAX%%" value="17">
<button type="button" class="btn alt" id="vt-plus" aria-label="eine Person mehr">+</button>
<small>folgt der Anzahl im Steuerpult</small></div>
<ul class="hin" id="vt-hin"></ul>
<div class="tablewrap"><table><thead><tr><th>Material</th><th>PDF</th><th>Hinweis</th></tr></thead><tbody id="vt-mat"></tbody></table></div>
<h3>Wer spielt mit?</h3>
<p>Rollen kommen in dieser Reihenfolge dazu. Grau = bei der gewählten Anzahl nicht dabei. Wer fehlt, gibt es in der Geschichte trotzdem; seine wichtigen Hinweise bekommen andere Rollen.</p>
<div class="tablewrap"><table class="bes"><thead><tr><th>Ab Person</th><th>Karte</th><th>Rolle</th><th>Was sie beiträgt</th></tr></thead><tbody id="vt-bes">%%BESETZUNG%%</tbody></table></div>
</section>

<section id="loesung"><h2>Lösung</h2>
<div class="zs" id="zs">
<h3 style="margin-top:0">Zeitschieber: Wer war wann wo?</h3>
<div class="zs-top">
<output class="zs-uhr" id="zs-uhr" for="zs-r">22:20</output>
<button class="btn" id="zs-play" type="button">▶ Abspielen</button>
<div class="zs-seg" role="group" aria-label="Plan wählen"><button type="button" data-zp="nordlicht" aria-pressed="true">Station Nordlicht</button><button type="button" data-zp="kapfrost" aria-pressed="false">Kap Frost</button></div>
<button class="btn alt" id="zs-full" type="button">Vollbild</button>
</div>
<input type="range" id="zs-r" min="0" max="50" step="1" value="0" aria-label="Uhrzeit, 22:20 bis 23:10">
<div class="zs-mom" id="zs-mom"></div>
<div class="zs-plan" id="zs-p-nordlicht">%%ZS_N%%</div>
<div class="zs-plan" id="zs-p-kapfrost" hidden>%%ZS_K%%</div>
<div class="zs-was" id="zs-was" aria-live="polite"></div>
<ul class="zs-wer" id="zs-wer"></ul>
<p><small>Punkte = Kürzel der Personen, weiß = Vahl, orange = Ana Ruiz. Blasse Punkte sind erschlossen: Der Text nennt nur die Zeit davor und danach. Wer keinen belegten Ort hat, steht unten als „ohne Ortsangabe“. Pfeiltasten: eine Minute vor oder zurück.</small></p>
</div>
%%LOESUNG%%
</section>

<section id="codes"><h2>Alle Codes</h2>
<p><small>Zum Nachdrucken verlorener Karten oder zum Testen: Ein Klick öffnet die Spielseite mit diesem Code in einem neuen Tab.</small></p>
<p class="ersatz">Ersatzcode für alle Rollen (ARGUS ohne Netz): <code>%%ERSATZ_WORT%%-</code> und die Anzahl der Mitspielenden, z. B. <code>%%ERSATZ_WORT%%-14</code></p>
<div class="tablewrap"><table><thead><tr><th>Nr.</th><th>Rolle</th><th>Code</th><th>Dabei</th></tr></thead><tbody>%%CODES%%</tbody></table></div>
</section>
</main>

<script>
// Steuerpult: setzt den Spielstand im Worker (src/worker.js, /api/stand)
(()=>{
const $=id=>document.getElementById(id),API="../api/stand",VT=%%VT_JSON%%,MIN=%%MIN%%,MAX=%%MAX%%,KEY="nordlicht-anzahl";
const NAMEN=%%NAMEN%%,AN=Object.assign({alle:"alle",nordlicht:"Station Nordlicht",kapfrost:"Kap Frost",beobachter:"Ethik-Beobachtung"},NAMEN);
let stand=null,ok=false,busy=false,uhr={laeuft:false,funk:false},gewaehlt=null,serverN=null,gemeldetN=null;
try{gewaehlt=+localStorage.getItem(KEY)||null}catch(e){}
const zeit=t=>new Date(t).toLocaleTimeString("de-DE",{hour:"2-digit",minute:"2-digit"});
const sperre=()=>busy||!ok;
const klemme=n=>Math.min(MAX,Math.max(MIN,Math.round(n)));
function waehle(n){if(!Number.isFinite(n))return;gewaehlt=klemme(n);try{localStorage.setItem(KEY,gewaehlt)}catch(e){}zeige()}
function zeige(){
 const s=stand||{},an=!!s.argus,st=$("lv-st"),n=s.anzahl||null;
 // Anzahl: eine neue Zahl vom Server übernimmt die Auswahl (z. B. von einem zweiten Gerät)
 if(n&&n!==serverN){serverN=n;gewaehlt=n;try{localStorage.setItem(KEY,n)}catch(e){}}
 if(!n)serverN=null;
 const w=gewaehlt,inp=$("anz");
 if(document.activeElement!==inp)inp.value=w||"";
 $("anz-go").disabled=sperre()||!w||w===n;
 $("anz-go").textContent=n&&w&&w!==n?`${w} übernehmen`:"Übernehmen";
 $("anz-info").textContent=w?`${VT[w].kurz} · ${VT[w].kf?"mit":"ohne"} Kap Frost${VT[w].fehlen?" · nicht dabei: "+VT[w].fehlen:""}`:`Zahl wählen (${MIN}–${MAX}).`;
 const as=$("anz-st");as.className="lvst"+(!ok?" aus":n?" an":"");
 as.textContent=!ok?"Keine Verbindung zum Server. Bitte das Netz prüfen."
  :n?(w!==n?`Eingestellt sind ${n} Personen. Zum Ändern „${w} übernehmen“ drücken.`:`Eingestellt: ${n} Personen. Die Handys wissen Bescheid.`)
  :"Noch keine Anzahl eingestellt.";
 const fuer=n||w;
 $("ersatz").textContent=fuer?VT[fuer].ersatz:"%%ERSATZ_WORT%%-…";
 if(fuer!==gemeldetN&&fuer){gemeldetN=fuer;dispatchEvent(new CustomEvent("nordlicht-anzahl",{detail:{n:fuer,kf:VT[fuer].kf,fest:!!n}}))}
 // ARGUS
 $("lv-go").disabled=sperre()||an||!n;
 $("lv-go").textContent=an?"Freigeschaltet ✓":"Neue Infos freischalten";
 $("argus-weg").hidden=!an;$("argus-weg").disabled=sperre();
 st.className="lvst"+(!ok?" aus":an?" an":"");
 if(!ok)st.textContent="Keine Verbindung zum Server. Bitte das Netz prüfen.";
 else if(an)st.textContent=`Freigeschaltet um ${zeit(s.zeit)} Uhr · für ${n} Personen. Alle Handys mit Netz zeigen jetzt die neuen Infos.`;
 else st.textContent=n?"ARGUS ist noch offline. Bereit zum Freischalten.":"ARGUS ist noch offline. Bitte zuerst die Anzahl übernehmen.";
 // Funkfenster
 const f=$("funk-go"),fs=$("funk-st");
 f.disabled=sperre();f.textContent=s.funk?"Funkfenster schließen":"Funkfenster öffnen";f.classList.toggle("an",!!s.funk);
 fs.className="zst"+(s.funk?" an":"");fs.textContent=s.funk?`Funkfenster offen seit ${zeit(s.funkZeit)} Uhr.`:"Funk ist geschlossen.";
 const tip=$("funk-tip"),soll=uhr.laeuft&&uhr.funk!==!!s.funk;
 tip.hidden=!(ok&&soll);tip.textContent=uhr.funk?"Laut Spieluhr ist jetzt ein Funkfenster: öffnen.":"Laut Spieluhr ist das Funkfenster vorbei: schließen.";
 f.classList.toggle("puls",ok&&soll);
 // Spielende
 const e=$("ende-go"),es=$("ende-st");
 e.disabled=sperre();e.textContent=s.ende?"Spielende zurücknehmen":"Spielende anzeigen";e.classList.toggle("an",!!s.ende);
 es.className="zst"+(s.ende?" an":"");es.textContent=s.ende?`Spielende angezeigt seit ${zeit(s.endeZeit)} Uhr.`:"Das Spiel läuft.";
 // Nachrichten
 const t=$("msg-text").value.trim();
 $("msg-go").disabled=sperre()||!t;$("msg-z").textContent=t?`${t.length}/500`:"";
 const liste=(s.nachrichten||[]).slice().reverse(),ul=$("msg-list"),sig=JSON.stringify([liste,busy,ok]);
 if(ul.dataset.sig!==sig){ul.dataset.sig=sig;ul.replaceChildren(...liste.map(m=>{
  const li=document.createElement("li"),d=document.createElement("div"),k=document.createElement("small"),p=document.createElement("p"),b=document.createElement("button");
  k.textContent=`${zeit(m.zeit)} Uhr · an ${AN[m.an]||m.an}`;p.textContent=m.text;d.append(k,p);
  b.type="button";b.textContent="Löschen";b.disabled=sperre();b.onclick=()=>{if(confirm("Diese Nachricht auf allen Handys löschen?"))senden({loeschen:m.id})};
  li.append(d,b);return li}))}
 $("lv-reset").disabled=sperre();
}
async function laden(){if(busy)return;try{const r=await fetch(API,{cache:"no-store"});if(!r.ok)throw 0;stand=await r.json();ok=true}catch(e){ok=false}zeige()}
async function senden(aktion){
 busy=true;zeige();let gut=false;
 try{const r=await fetch(API,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(aktion)});
  if(!r.ok)throw 0;stand=await r.json();ok=true;gut=true}
 catch(e){alert("Das hat nicht geklappt. Bitte das Netz prüfen und noch einmal versuchen.")}
 busy=false;zeige();return gut;
}
$("anz-minus").onclick=()=>waehle((gewaehlt||18)-1);
$("anz-plus").onclick=()=>waehle((gewaehlt||16)+1);
$("anz").onchange=e=>waehle(parseInt(e.target.value,10));
$("anz").onkeydown=e=>{if(e.key==="Enter"){waehle(parseInt(e.target.value,10));if(!$("anz-go").disabled)$("anz-go").click()}};
$("anz-go").onclick=()=>{const w=gewaehlt;if(!w)return;
 if(stand&&stand.argus&&!confirm(`ARGUS ist schon frei. Trotzdem auf ${w} Personen ändern? Die Handys zeigen dann die Texte für ${w}.`))return;
 senden({anzahl:w})};
$("lv-go").onclick=()=>{const n=stand&&stand.anzahl;if(n&&confirm(`Neue Infos jetzt auf allen Handys freischalten (${n} Personen)?`))senden({argus:true})};
$("argus-weg").onclick=()=>{if(confirm("ARGUS-Freischaltung zurücknehmen? Die Handys zeigen ARGUS dann wieder als offline."))senden({argus:false})};
$("funk-go").onclick=()=>senden({funk:!(stand&&stand.funk)});
$("ende-go").onclick=()=>{const an=!(stand&&stand.ende);if(!an||confirm("Spielende jetzt auf allen Handys anzeigen?"))senden({ende:an})};
$("msg-text").oninput=zeige;
$("msg-go").onclick=async()=>{const text=$("msg-text").value.trim(),an=$("msg-an").value;
 if(text&&await senden({nachricht:{an,text}}))$("msg-text").value="";zeige()};
$("lv-reset").onclick=()=>{if(confirm("Alles zurücksetzen? Anzahl offen, ARGUS offline, Funk zu, kein Spielende, alle Nachrichten gelöscht. Das ist für die nächste Runde gedacht."))senden({neu:true})};
addEventListener("nordlicht-uhr",e=>{uhr=e.detail;zeige()});
laden();setInterval(laden,5000);
})();
// Kartenverteilung: folgt der Anzahl im Steuerpult, lässt sich aber auch hier durchspielen
(()=>{
const $=id=>document.getElementById(id),VT=%%VT_JSON%%,MIN=%%MIN%%,MAX=%%MAX%%;
const esc=t=>String(t).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
let n=17;
function zeige(){
 $("vt-n").value=n;
 $("vt-mat").innerHTML=VT[n].mat;
 $("vt-hin").innerHTML=VT[n].hin.map(h=>`<li>${esc(h)}</li>`).join("");
 document.querySelectorAll("#vt-bes tr[data-nr]").forEach(tr=>tr.classList.toggle("aus",+tr.dataset.nr>n));
}
const setze=x=>{if(Number.isFinite(x)){n=Math.min(MAX,Math.max(MIN,Math.round(x)));zeige()}};
$("vt-minus").onclick=()=>setze(n-1);$("vt-plus").onclick=()=>setze(n+1);
$("vt-n").onchange=e=>setze(parseInt(e.target.value,10));
addEventListener("nordlicht-anzahl",e=>setze(e.detail.n));
zeige();
})();
(()=>{
const P=%%PLAN_JSON%%, KEY="nordlicht-spieluhr", $=id=>document.getElementById(id);
let s={start:null,off:0,kf:true,snd:true};
try{Object.assign(s,JSON.parse(localStorage.getItem(KEY)||"{}"))}catch(e){}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(s))}catch(e){}};
const ms=()=>s.start?Date.now()-s.start:s.off;
const fmt=t=>{t=Math.max(0,Math.floor(t/1000));return String(Math.floor(t/60)).padStart(2,"0")+":"+String(t%60).padStart(2,"0")};
$("kf").checked=s.kf;$("snd").checked=s.snd;
// Zeitleiste zeichnen
const bar=$("bar");
const mark=(a,b,c)=>{const i=document.createElement("i");i.className=c;i.style.left=(a/P.dauer*100)+"%";i.style.width=((b-a)/P.dauer*100)+"%";bar.appendChild(i);return i};
P.phasen.forEach((p,k)=>{if(k)mark(p.von,p.von+.25,"")});
const funkMarks=P.funk.map(m=>mark(m,m+1,"f"));
mark(P.server,P.server+1,"s");
let ctx=null,last="",gemeldet={laeuft:false,funk:false};
function beep(hz,len){if(!s.snd)return;try{ctx=ctx||new (window.AudioContext||window.webkitAudioContext)();
 const o=ctx.createOscillator(),g=ctx.createGain();o.frequency.value=hz;o.connect(g);g.connect(ctx.destination);
 g.gain.setValueAtTime(.0001,ctx.currentTime);g.gain.exponentialRampToValueAtTime(.4,ctx.currentTime+.02);
 g.gain.exponentialRampToValueAtTime(.0001,ctx.currentTime+len);o.start();o.stop(ctx.currentTime+len)}catch(e){}}
function tick(){
 const t=ms(),m=t/60000;
 $("clk").textContent=fmt(t);
 $("prog").style.width=Math.min(100,m/P.dauer*100)+"%";
 funkMarks.forEach(e=>e.style.display=s.kf?"":"none");
 const ph=P.phasen.find(p=>m>=p.von&&m<p.bis);
 $("ph").textContent=!s.start&&!t?"Noch nicht gestartet":ph?`${ph.titel} (Min. ${ph.von}–${ph.bis})`:"Ende der Doppelstunde";
 const fk=$("fk");let st="",txt="",cls="funk";
 const open=s.kf?P.funk.find(f=>m>=f&&m<f+1):undefined;
 if(open!==undefined){st="f"+open;cls+=" on";txt=`FUNKFENSTER OFFEN · noch ${fmt((open+1)*60000-t)}`}
 else if(m>=P.server&&m<P.server+1){st="srv";cls+=" srv";txt="ARGUS ist online: jetzt oben „Neue Infos freischalten“ drücken"}
 else{const nx=s.kf?P.funk.find(f=>f>m):undefined;
  txt=nx!==undefined?`Funk geschlossen · nächstes Funkfenster in ${fmt(nx*60000-t)}`:(s.start||t?(s.kf?"Keine Funkfenster mehr":"Spiel ohne Kap Frost: keine Funkfenster"):"Start drücken, sobald die Stunde beginnt.")}
 fk.className=cls;fk.textContent=txt;
 const meld={laeuft:!!(s.start&&s.kf),funk:open!==undefined};
 if(meld.laeuft!==gemeldet.laeuft||meld.funk!==gemeldet.funk){gemeldet=meld;dispatchEvent(new CustomEvent("nordlicht-uhr",{detail:meld}))}
 if(s.start&&st!==last){if(st.startsWith("f"))beep(880,.6);else if(st==="srv")beep(660,1);else if(last.startsWith("f"))beep(440,.5)}
 last=st;
 $("go").textContent=s.start?"Pause":(t?"Weiter":"Start");
}
$("go").onclick=()=>{if(s.start){s.off=ms();s.start=null}else{s.start=Date.now()-s.off;beep(1,.01)}save();tick()};
const shift=d=>{if(s.start)s.start-=d;else s.off=Math.max(0,s.off+d);if(s.start&&s.start>Date.now())s.start=Date.now();save();tick()};
$("plus").onclick=()=>shift(60000);$("minus").onclick=()=>shift(-60000);
$("reset").onclick=()=>{if(confirm("Spieluhr auf 00:00 zurücksetzen?")){s.start=null;s.off=0;last="";save();tick()}};
$("kf").onchange=e=>{s.kf=e.target.checked;save();tick()};
$("snd").onchange=e=>{s.snd=e.target.checked;save()};
addEventListener("nordlicht-anzahl",e=>{const d=e.detail;s.kf=d.kf;$("kf").checked=d.kf;
 $("kf-hint").textContent=`(${d.fest?"":"geplant: "}${d.n} Personen)`;save();tick()});
$("full").onclick=()=>{const u=$("uhr");document.fullscreenElement?document.exitFullscreen():u.requestFullscreen&&u.requestFullscreen()};
tick();setInterval(tick,250);
})();
// Zeitschieber: Personen als Punkte auf dem Plan (Daten: src/laufwege.py)
(()=>{
const Z=%%ZS_JSON%%,$=id=>document.getElementById(id),NS="http://www.w3.org/2000/svg";
const mi=t=>{const[h,m]=t.split(":").map(Number);return h*60+m},hm=m=>String(Math.floor(m/60)).padStart(2,"0")+":"+String(m%60).padStart(2,"0");
const VON=mi(Z.von),BIS=mi(Z.bis),PLAN={Nordlicht:"nordlicht","Kap Frost":"kapfrost"};
let plan="nordlicht",lauf=null;const boxen={};
const r=$("zs-r");r.max=BIS-VON;
function box(id){if(!boxen[id]){const el=document.querySelector(`#zs-p-${plan} [data-raum="${id}"]`);if(!el)return null;const r=el.getBBox(),b={x:r.x,y:r.y,w:r.width,h:r.height};anker(b,id);boxen[id]=b}return boxen[id]}
// Zimmer: Punkte dorthin, wo sie am wenigsten Beschriftung verdecken (lieber mittig und unten)
function anker(b,id){const cx=b.x+b.w/2;b.ax=cx;b.ay=b.y+b.h/2;b.flur=id.startsWith("flur")||b.h<70;if(b.flur)return;
 const txt=[...document.querySelectorAll(`#zs-p-${plan} svg text`)].filter(e=>!e.closest(".zs-ov")).map(e=>{const t=e.getBBox();return {x:t.x,y:t.y+2,width:t.width,height:Math.max(0,t.height-4)}});  // ohne Zeilenabstand
 const deckt=(x,y)=>txt.reduce((s,t)=>s+Math.max(0,Math.min(t.x+t.width,x+13)-Math.max(t.x,x-13))*Math.max(0,Math.min(t.y+t.height,y+13)-Math.max(t.y,y-13)),0);
 let best=Infinity;
 for(let y=b.y+b.h-14;y>=b.y+14;y-=2)for(const x of [cx,b.x+15,b.x+b.w-15]){const d=deckt(x,y)+(x===cx?0:15)+(b.y+b.h-14-y)/100;if(d<best){best=d;b.ax=x;b.ay=y}}}
const wo=(p,t)=>p.wege.find(w=>mi(w[0])<=t&&t<mi(w[1]));
function zeichne(){
 const t=VON+Number(r.value);$("zs-uhr").textContent=hm(t);
 const svg=document.querySelector(`#zs-p-${plan} svg`);
 let ov=svg.querySelector(".zs-ov");if(!ov){ov=document.createElementNS(NS,"g");ov.setAttribute("class","zs-ov");svg.appendChild(ov)}
 // Riegel ab 22:41
 let rg=ov.querySelector(".zs-riegel");const kk=plan==="nordlicht"&&box("kuehlkammer");
 if(kk&&!rg){rg=document.createElementNS(NS,"g");rg.setAttribute("class","zs-riegel");
  const fl=box("flur-labor"),cx=kk.x+kk.w/2,py=fl?fl.y+fl.h+14:kk.y+kk.h+54;
  rg.innerHTML=`<rect class="bar" x="${cx-18}" y="${kk.y+kk.h-4}" width="36" height="11" rx="2"/><rect class="pill" x="${cx-38}" y="${py-11}" width="76" height="22" rx="11"/><text x="${cx}" y="${py+4.5}">▲ Riegel zu</text>`;ov.insertBefore(rg,ov.firstChild)}
 if(rg)rg.style.display=t>=mi(Z.riegel)?"":"none";
 // Punkte: gleiche Stelle → nebeneinander (Flure) oder untereinander (Zimmer)
 const stellen={},liste=[];
 Z.personen.forEach(p=>{
  const w=wo(p,t),hier=PLAN[p.station]===plan;
  liste.push([p,w]);if(!w||!hier)return;
  const b=box(w[2]);if(!b)return;
  let x=b.ax,y=b.ay;
  if(w[3]){const n=box(w[3]);if(n){const m=16;x=Math.min(Math.max(n.x+n.w/2,b.x+m),b.x+b.w-m);y=Math.min(Math.max(n.y+n.h/2,b.y+m),b.y+b.h-m)}}
  const key=Math.round(x)+","+Math.round(y);(stellen[key]=stellen[key]||{b,x,y,ps:[]}).ps.push([p,w]);
 });
 const da=new Set();
 Object.values(stellen).forEach(({b,x,y,ps})=>ps.forEach(([p,w],i)=>{
  let px=x,py=y;
  if(b.flur){const s=i?(i%2?1:-1)*Math.ceil(i/2)*27:0;if(b.w>=b.h)px+=s;else py+=s}  // Flur: entlang des Flurs
  else{const sp=Math.max(1,Math.floor((b.w-2)/27)),zl=Math.floor(i/sp),n=Math.min(sp,ps.length-zl*sp),rw=(n-1)*27;  // Zimmer: Reihen
   px=Math.min(Math.max(x-rw/2,b.x+13),b.x+b.w-13-rw)+(i%sp)*27;py+=(y>b.y+b.h/2?-1:1)*zl*27}
  px=Math.min(Math.max(px,b.x+13),b.x+b.w-13);py=Math.min(Math.max(py,b.y+13),b.y+b.h-13);
  let g=ov.querySelector(`[data-p="${p.id}"]`);
  if(!g){g=document.createElementNS(NS,"g");g.dataset.p=p.id;g.innerHTML=`<circle r="13"/><text dy="4.5">${p.kurz}</text><title></title>`;ov.appendChild(g)}
  g.setAttribute("class","pt"+(p.id==="vahl"?" vahl":p.id==="3"?" ana":"")+(w[4]?"":" vage"));
  g.style.transform=`translate(${px}px,${py}px)`;g.querySelector("title").textContent=`${p.name} · ${Z.raeume[w[2]]}`;g.style.display="";da.add(p.id);
 }));
 ov.querySelectorAll(".pt").forEach(g=>{if(!da.has(g.dataset.p))g.style.display="none"});
 // Was passiert (LOESUNG.md, Laufwege)
 const ev=Z.ereignisse.filter(e=>mi(e[0])<=t&&t<=mi(e[1]));
 $("zs-was").innerHTML=ev.length?ev.map(e=>`<p><b>${e[0]===e[1]?e[0]:e[0]+"–"+e[1]}</b>${e[2].replace(/[&<>]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]))}</p>`).join(""):"<p><small>Kein Eintrag in der Lösungstabelle für diese Minute.</small></p>";
 // Wer ist wo (nur Personen der gewählten Station)
 $("zs-wer").innerHTML=liste.filter(([p])=>PLAN[p.station]===plan).map(([p,w])=>
  `<li><span class="k">${p.kurz}</span>${p.name}: ${w?`<span class="${w[4]?"":"vage"}">${Z.raeume[w[2]]}${w[4]?"":" (erschlossen)"}</span>`:'<span class="vage">ohne Ortsangabe</span>'}</li>`).join("");
 document.querySelectorAll("#zs-mom button").forEach(b=>b.setAttribute("aria-current",String(mi(b.dataset.t)===t)));
}
$("zs-mom").innerHTML=Z.momente.map(([t,txt])=>`<button type="button" data-t="${t}" class="${t===Z.riegel?"riegel":""}">${t} ${txt}</button>`).join("");
$("zs-mom").onclick=e=>{const b=e.target.closest("button");if(b){stopp();r.value=mi(b.dataset.t)-VON;zeichne()}};
r.oninput=()=>{stopp();zeichne()};
function stopp(){if(lauf){clearInterval(lauf);lauf=null;$("zs-play").textContent="▶ Abspielen"}}
$("zs-play").onclick=()=>{if(lauf)return stopp();if(Number(r.value)>=Number(r.max))r.value=0;
 $("zs-play").textContent="❚❚ Pause";lauf=setInterval(()=>{if(Number(r.value)>=Number(r.max))return stopp();r.value=Number(r.value)+1;zeichne()},1200);zeichne()};
document.querySelectorAll("[data-zp]").forEach(b=>b.onclick=()=>{plan=b.dataset.zp;
 document.querySelectorAll("[data-zp]").forEach(x=>x.setAttribute("aria-pressed",String(x===b)));
 for(const k of ["nordlicht","kapfrost"])$("zs-p-"+k).hidden=k!==plan;
 for(const k in boxen)delete boxen[k];zeichne()});
$("zs-full").onclick=()=>{const z=$("zs");document.fullscreenElement?document.exitFullscreen():z.requestFullscreen&&z.requestFullscreen()};
zeichne();
})();
</script>
</body></html>
"""
