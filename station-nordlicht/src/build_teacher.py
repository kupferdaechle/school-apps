"""Lehrkraft-Bereich (dist/lehrkraft/index.html).

NUR hinter Cloudflare Access veröffentlichen: enthält die Lösung.
Minutenplan, Kartenverteilung und Diskussionsimpulse sind Vorschläge und
können hier frei angepasst werden; Rollen und Lösung kommen unverändert aus
data.py und LOESUNG.md.
"""
import html
import json
import re

import qrcode
import qrcode.image.svg

from data import ROLES
from build_page import FAVICON

DAUER = 90
SERVER_MIN = 35  # ARGUS freischalten (Knopf oben im Lehrkraft-Bereich)
FUNK = [20, 25, 30, 40, 45, 50, 55]  # Funkfenster: jeweils 1 Minute ab dieser Minute (nur mit Kap Frost)

# (von, bis, Phase, Was passiert)
ABLAUF = [
    (0, 5, "Einstieg",
     "Nordlicht-Gruppe und Kap-Frost-Gruppe räumlich trennen (im 10er-Spiel entfällt Kap Frost). "
     "Lagebericht der Leitstelle vorlesen (steht auch oben auf der Spielseite) und die Spielregeln kurz erklären."),
    (5, 15, "Rollen ziehen und lesen",
     "Rollenkarten verdeckt ziehen, QR-Code scannen oder Code eintippen, Namensschild nehmen. "
     "Danach die Rollenkarten wieder einsammeln, damit niemand fremde Codes scannt. "
     "Rolle still lesen (ca. 7 Min.), Grundriss und Ermittlungsbogen austeilen."),
    (15, 35, "Runde 1: Befragung",
     "Freie Befragung in der Ich-Form, Ermittlungsbogen ausfüllen. "
     "Mit Kap Frost: Funkfenster in Min. 20, 25 und 30, jeweils 1 Minute."),
    (35, 40, "ARGUS ist online",
     "Oben bei „Neue Infos freischalten“ den Knopf drücken: Alle Handys zeigen dann das ARGUS-Protokoll "
     "und die neuen Hinweise. Wer kein Netz hat, bekommt seine Server-Karte (aurora-… im Spiel mit Kap Frost, "
     "argus-… im 10er-Spiel). Alle lesen Protokoll und neue Hinweise."),
    (40, 60, "Runde 2: Befragung mit Protokoll",
     "Weiter ermitteln, jetzt mit dem ARGUS-Protokoll. "
     "Mit Kap Frost: Funkfenster in Min. 40, 45, 50 und 55, jeweils 1 Minute."),
    (60, 65, "Schuldfrage aufschreiben",
     "Spiel beenden. Jede Person schreibt in ihrer Rolle auf: Wer trägt Schuld an Vahls Tod, wie viel, und warum? "
     "(Diese Aufgabe steht am Ende der Spielseite.)"),
    (65, 75, "Auflösung",
     "Kurze Abstimmung: Wer hat den Riegel vorgeschoben? Dann Auflösung mit dem Abschnitt „Lösung“ "
     "(Tatfenster und Laufwege, am besten mit dem Grundriss am Beamer)."),
    (75, 90, "Freie Diskussion",
     "Aus der Rolle aussteigen. Mitverantwortung besprechen (siehe Lösung) und die eigenen Schuldzettel vergleichen."),
]

IMPULSE = [  # Vorschlag für die freie Diskussion
    "Ana wollte Vahl nur „kurz“ einsperren. Ist sie trotzdem schuld an seinem Tod?",
    "Larsen hat eine Anweisung befolgt, Okafor hat sie gegeben. Wer trägt mehr Verantwortung?",
    "Wielicki hat das Klopfen gehört und ist gegangen. Ist Nichtstun weniger schlimm als Tun?",
    "Vertuschen, fälschen, löschen, wegsehen: Welche „kleine“ Entscheidung hat am meisten zum Tod beigetragen?",
]

# Kap-Frost-Rollen kommen ab der 11. Person in Nummernfolge dazu (K11, K12, … K17).
# Der Text sagt der Lehrkraft, was die jeweilige Rolle ins Spiel bringt.
KAPFROST_REIHENFOLGE = [
    (11, "Vahls letzter Funkspruch aus dem Archiv; wollte Co-Autor werden"),
    (12, "gelöschte Notrufe 22:47–22:58 und Brandts Funkgespräch; Mitverantwortung"),
    (13, "hat Anas Nachrichten (22:38 und 23:15), der stärkste Hinweis auf die Täterin"),
    (14, "erklärt die Technik: Notknopf braucht Stromkreis C; Mitverantwortung (keine mechanische Öffnung)"),
    (15, "April-Vorfall und Treibstoffbericht „9 Tage“; belastet Okafor"),
    (16, "Vahls Herzleiden 2021; ergänzt das gefälschte Attest von Sommer"),
    (17, "Außenkamera: Gestalt am Notausgang, rote Mütze um 22:50, Glimmen um 23:06"),
]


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
            uebrig += [n for n in nums if n not in nummern]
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


def verteilung(pages_info):
    by_n = {r["n"]: r for r in ROLES}
    nord = [num(r) for r in ROLES if r["station"] == "Nordlicht"]
    kap_all = [num(by_n[n]) for n, _ in KAPFROST_REIHENFOLGE]

    def zeile(was, s, extra=""):
        return f"<tr><td>{was}</td><td class='nw'>{s}</td><td>{extra}</td></tr>"

    # 10 Personen
    rk, rk_rest = seiten(pages_info, "Rollenkarten", nord)
    sk, _ = seiten(pages_info, "Server-Karten argus-", nord)
    ns, ns_rest = seiten(pages_info, "Namensschilder", nord)
    t10 = "".join([
        zeile("Rollenkarten N01–N10", seitentext(rk), f"{', '.join(rk_rest)} beiseitelegen" if rk_rest else ""),
        zeile("Server-Karten <b>argus-…</b> (10er)", seitentext(sk), "erst bei Min. 35 austeilen"),
        zeile("Namensschilder N01–N10", seitentext(ns), ""),
        zeile("Grundriss Station Nordlicht", seitentext(seite_von(pages_info, "Grundriss Station")), "für jede Kleingruppe"),
        zeile("Ermittlungsbogen", seitentext(seite_von(pages_info, "Ermittlungsbogen")), "für jede Kleingruppe"),
    ])

    # 11–17 Personen
    alle = nord + kap_all
    rk, _ = seiten(pages_info, "Rollenkarten", alle)
    sk, _ = seiten(pages_info, "Server-Karten aurora-", alle)
    ns, _ = seiten(pages_info, "Namensschilder", alle)
    t17 = "".join([
        zeile("Rollenkarten N01–N10 + Kap Frost laut Tabelle", seitentext(rk), "nicht benötigte K-Karten beiseitelegen"),
        zeile("Server-Karten <b>aurora-…</b> (mit Kap Frost)", seitentext(sk), "für alle, auch Nordlicht; erst bei Min. 35"),
        zeile("Namensschilder", seitentext(ns), ""),
        zeile("Grundriss Station Nordlicht", seitentext(seite_von(pages_info, "Grundriss Station")), "Nordlicht-Kleingruppen + 1× Kap Frost"),
        zeile("Grundriss Außencamp Kap Frost", seitentext(seite_von(pages_info, "Grundriss Außencamp")), "Kap-Frost-Gruppe"),
        zeile("Ermittlungsbogen", seitentext(seite_von(pages_info, "Ermittlungsbogen")), "Nordlicht-Kleingruppen"),
    ])
    reihen = ""
    for i, (n, grund) in enumerate(KAPFROST_REIHENFOLGE):
        r = by_n[n]
        reihen += (f"<tr><td class='nw'>{11 + i}</td><td class='nw'><b>{num(r)}</b> {esc(r['name'])}</td>"
                   f"<td>{esc(grund)}</td></tr>")
    return t10, t17, reihen


def codes_table(base_url):
    rows = ""
    for r in ROLES:
        def link(c):
            return f'<a href="{esc(base_url)}#{esc(c)}" target="_blank" rel="noopener"><code>{esc(c)}</code></a>'
        argus = link("argus-" + r["code"]) if r["n"] <= 10 else "–"
        rows += (f"<tr><td class='nw'>{num(r)}</td><td>{esc(r['name'])}<br><small>{esc(r['job'])}</small></td>"
                 f"<td>{link(r['code'])}</td><td>{link('aurora-' + r['code'])}</td><td>{argus}</td></tr>")
    return rows


def build(base_url, loesung_md, pages_info, pdf_name, pdf_kb, plan_files, qr_zip, qr_csv):
    ablauf_rows = "".join(
        f"<tr><td class='nw'>{a}–{b}</td><td><b>{esc(t)}</b><br>{esc(d)}"
        + ("<ul class='imp'>" + "".join(f"<li>{esc(q)}</li>" for q in IMPULSE) + "</ul>" if t == "Freie Diskussion" else "")
        + "</td></tr>"
        for a, b, t, d in ABLAUF)
    t10, t17, reihen = verteilung(pages_info)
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
        "%%PLANS%%": plans_html,
        "%%ABLAUF%%": ablauf_rows,
        "%%T10%%": t10,
        "%%T17%%": t17,
        "%%REIHEN%%": reihen,
        "%%LOESUNG%%": md_to_html(loesung_md),
        "%%CODES%%": codes_table(base_url),
        "%%PLAN_JSON%%": json.dumps(plan, ensure_ascii=False),
        "%%FUNK_TEXT%%": ", ".join(str(m) for m in FUNK),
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
@media print{nav,#uhr,.btn{display:none}section{break-inside:avoid;border:0;padding:0}body{background:#fff}}
</style></head><body>
<header class="top"><div class="w"><span class="lock">Nur für Lehrkräfte · geschützt</span>
<h1>Station Nordlicht · Spielleitung</h1>
<p>Krimi-Rollenspiel „Tod im Eis“ · Ethik Oberstufe · Doppelstunde · 10 oder 11–17 Personen</p></div></header>
<nav aria-label="Abschnitte"><div class="w"><a href="#live">Freischalten</a><a href="#material">Material</a><a href="#ablauf">Ablauf</a><a href="#uhr">Spieluhr</a><a href="#verteilung">Kartenverteilung</a><a href="#loesung">Lösung</a><a href="#codes">Codes</a></div></nav>
<main>

<section id="live"><h2>Neue Infos freischalten</h2>
<p>Ein Knopfdruck schaltet ARGUS auf allen Handys frei: Protokoll, „Neu nur für dich“ und das neue Ziel. Die Handys fragen alle 5 Sekunden nach.</p>
<fieldset class="wahl"><legend>Wie viele spielen mit?</legend>
<label><input type="radio" name="var" value="v"> 10 Personen · nur Nordlicht</label>
<label><input type="radio" name="var" value="u"> 11–17 Personen · mit Kap Frost</label>
</fieldset>
<p><button class="btn big" id="lv-go" disabled>Neue Infos freischalten</button></p>
<p class="lvst" id="lv-st" role="status" aria-live="polite">Verbinde mit dem Server …</p>
<p><button class="btn alt" id="lv-reset" disabled>Zurücksetzen für die nächste Runde</button></p>
<p><small>Vor jeder Stunde zurücksetzen. Handys ohne Netz bekommen ihre Server-Karte aus dem Druck-PDF.</small></p>
</section>

<section id="material"><h2>Material</h2>
<div class="grid">
<div><h3 style="margin-top:0">Druck-PDF</h3>
<p>Rollenkarten mit QR-Code, Server-Karten (aurora-… und argus-…), Namensschilder, Grundrisse und Ermittlungsbogen.<br><small>%%PDF_INFO%%</small></p>
<p><a class="btn" href="%%PDF%%" download>Druck-PDF herunterladen</a></p>
<p><small>Einseitig in Farbe drucken, Karten an den gestrichelten Linien schneiden.</small></p></div>
<div><h3 style="margin-top:0">QR-Codes der Rollen</h3>
<p>Die 17 festen QR-Codes einzeln als SVG-Dateien, dazu eine Liste mit Rolle, Code und Link (CSV für Excel).</p>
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
<label><input type="checkbox" id="kf" checked> mit Kap Frost (Funkfenster)</label>
<label><input type="checkbox" id="snd" checked> Signalton</label>
</div>
</section>

<section id="verteilung"><h2>Kartenverteilung</h2>
<div class="grid">
<div><h3 style="margin-top:0">10 Personen · nur Nordlicht</h3>
<div class="tablewrap"><table><thead><tr><th>Material</th><th>PDF</th><th>Hinweis</th></tr></thead><tbody>%%T10%%</tbody></table></div>
<p class="note">Kein Kap Frost, also auch keine Funkfenster: Die Regel dazu auf der Spielseite gilt in diesem Spiel nicht. Bei der Spieluhr „mit Kap Frost“ abwählen.</p></div>
<div><h3 style="margin-top:0">11–17 Personen · mit Kap Frost</h3>
<div class="tablewrap"><table><thead><tr><th>Material</th><th>PDF</th><th>Hinweis</th></tr></thead><tbody>%%T17%%</tbody></table></div>
<p>Immer alle zehn Nordlicht-Rollen (N01–N10) vergeben, Ana Ruiz (N03) muss dabei sein. Kap-Frost-Rollen kommen in Nummernfolge dazu:</p>
<div class="tablewrap"><table><thead><tr><th>Ab Person</th><th>Rolle</th><th>Was die Rolle beiträgt</th></tr></thead><tbody>%%REIHEN%%</tbody></table></div>
<p><small>Bei 11–12 Personen ist Kap Frost sehr klein; die Gruppe dort braucht dann vor allem die Funkfenster.</small></p></div>
</div></section>

<section id="loesung"><h2>Lösung</h2>
%%LOESUNG%%
</section>

<section id="codes"><h2>Alle Codes</h2>
<p><small>Zum Nachdrucken verlorener Karten oder zum Testen: Ein Klick öffnet die Spielseite mit diesem Code in einem neuen Tab.</small></p>
<div class="tablewrap"><table><thead><tr><th>Nr.</th><th>Rolle</th><th>Rollencode</th><th>Server (mit Kap Frost)</th><th>Server (10er)</th></tr></thead><tbody>%%CODES%%</tbody></table></div>
</section>
</main>

<script>
// Freischalten: setzt den Spielstand im Worker (src/worker.js, /api/stand)
(()=>{
const $=id=>document.getElementById(id),API="../api/stand",NAME={u:"mit Kap Frost",v:"nur Nordlicht (10 Personen)"};
let stand=null,ok=false,busy=false;
const wahl=()=>{const r=document.querySelector('input[name="var"]:checked');return r?r.value:null};
function zeige(){
 const an=!!(stand&&stand.argus),st=$("lv-st");
 document.querySelectorAll('input[name="var"]').forEach(r=>{r.disabled=an||busy;if(an)r.checked=r.value===stand.argus});
 $("lv-go").disabled=busy||!ok||an||!wahl();
 $("lv-go").textContent=an?"Freigeschaltet ✓":"Neue Infos freischalten";
 $("lv-reset").disabled=busy||!ok||!an;
 st.className="lvst"+(!ok?" aus":an?" an":"");
 if(!ok)st.textContent="Keine Verbindung zum Server. Bitte das Netz prüfen.";
 else if(an){const t=new Date(stand.zeit).toLocaleTimeString("de-DE",{hour:"2-digit",minute:"2-digit"});
  st.textContent=`Freigeschaltet um ${t} Uhr · ${NAME[stand.argus]}. Alle Handys mit Netz zeigen jetzt die neuen Infos.`}
 else st.textContent=wahl()?"ARGUS ist noch offline. Bereit zum Freischalten.":"ARGUS ist noch offline. Bitte zuerst auswählen, wie viele mitspielen.";
}
async function laden(){if(busy)return;try{const r=await fetch(API,{cache:"no-store"});if(!r.ok)throw 0;stand=await r.json();ok=true}catch(e){ok=false}zeige()}
async function setzen(argus){
 busy=true;zeige();
 try{const r=await fetch(API,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({argus})});
  if(!r.ok)throw 0;stand=await r.json();ok=true}
 catch(e){alert("Das hat nicht geklappt. Bitte das Netz prüfen und noch einmal versuchen.")}
 busy=false;zeige();
}
document.querySelectorAll('input[name="var"]').forEach(r=>r.onchange=zeige);
$("lv-go").onclick=()=>{const w=wahl();if(w&&confirm(`Neue Infos jetzt auf allen Handys freischalten (${NAME[w]})?`))setzen(w)};
$("lv-reset").onclick=()=>{if(confirm("Freischaltung zurücknehmen? Die Handys zeigen ARGUS dann wieder als offline. Das ist für die nächste Runde gedacht."))setzen(null)};
laden();setInterval(laden,5000);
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
let ctx=null,last="";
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
$("full").onclick=()=>{const u=$("uhr");document.fullscreenElement?document.exitFullscreen():u.requestFullscreen&&u.requestFullscreen()};
tick();setInterval(tick,250);
})();
</script>
</body></html>
"""
