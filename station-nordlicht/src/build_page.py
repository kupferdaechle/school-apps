"""Erzeugt die öffentliche Spielseite (dist/index.html).

Aufbau wie eine App mit Reitern unten:
  Lage      Titel, Code-Eingabe, Lagebericht, Spielregeln
  Rolle     die eigene Rolle (nach QR-Scan oder Code)
  Plan      beide Grundrisse, Räume antippbar: Angaben aus dem Plan, Bewohner,
            mit Rolle die eigenen Zeiten in diesem Raum, nach ARGUS auch dessen
            Einträge (orte.py)
  Personen  alle Personen mit dem, was alle über sie wissen; wer heute nicht
            mitspielt, ist markiert (Nordlicht-Personen mit ihrer Aussage)
  ARGUS     Server-Daten, sobald die Lehrkraft sie freischaltet

Mit Rolle fragt die Seite alle 5 Sekunden den Spielstand ab (src/worker.js,
/api/stand): Anzahl der Mitspielenden, ARGUS frei, Funkfenster offen,
Spielende, Nachrichten. Die Anzahl bestimmt, welche Bausteine die Updates
haben (src/besetzung.py). Ethik-Beobachter (ab 18) haben eine eigene Ansicht.
"""
import base64
import html
import json

import build_plans
import besetzung
from data import (ARGUS, AUSSAGEN, BEOB_AUFTRAG, BEOB_UPD, BEOB_UPD_ZIEL, BEOB_ZIEL, BEOBACHTER, INTRO, ROLES,
                  RULES, UPD)
from orte import ABEND_ORTE, ARGUS_ORTE, RAEUME

# Gemeinsamer Ersatzcode für Handys ohne Netz: Die Lehrkraft zeigt ihn am Beamer,
# eingetippt schaltet er ARGUS für die bereits geöffnete Rolle frei. Die Zahl
# hinten ist die Anzahl der Mitspielenden (eisbrecher-14); "eisbrecher" allein = 17.
ERSATZ_WORT = "eisbrecher"


def ersatzcode(n):
    return f"{ERSATZ_WORT}-{besetzung.pruefe(n)}"


ERSATZ = {ERSATZ_WORT: 17, **{ersatzcode(n): n for n in range(besetzung.MIN, besetzung.MAX + 1)}}
# Aufgabe zum Spielende (steht unter ARGUS und erscheint beim Spielende in der Rolle)
SCHLUSS = "Zum Schluss: Wer trägt Schuld an Vahls Tod, und wie viel? Schreib deine Antwort mit Begründung auf."
SCHLUSS_BEOB = ("Zum Schluss: Ergänze deinen Beobachtungsbogen. Wer hat Verantwortung übernommen, wer hat sie "
                "abgeschoben? Bereite zwei Beispiele für die Diskussion vor.")
FUNK_REGEL = next(i for i, r in enumerate(RULES) if "Funkfenster" in r)  # gilt nur mit Kap Frost

# Selbst gehostete Schriften (statt Google Fonts): offline nutzbar, keine Daten an Dritte.
FONTS = [  # (Familie, Gewicht, Datei in assets/fonts/)
    ("Barlow", 400, "barlow-400.woff2"),
    ("Barlow", 500, "barlow-500.woff2"),
    ("Barlow", 600, "barlow-600.woff2"),
    ("Barlow Condensed", 600, "barlow-condensed-600.woff2"),
    ("Barlow Condensed", 700, "barlow-condensed-700.woff2"),
    ("IBM Plex Mono", 400, "ibm-plex-mono-400.woff2"),
    ("IBM Plex Mono", 500, "ibm-plex-mono-500.woff2"),
]
FONT_FACES = "\n".join(
    f'@font-face{{font-family:"{fam}";font-style:normal;font-weight:{w};font-display:swap;src:url(fonts/{f}) format("woff2")}}'
    for fam, w, f in FONTS)
FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Crect width='32' height='32' rx='6' fill='%2307131f'/%3E"
           "%3Cpath d='M3 15C9 7 15 18 21 11S29 8 30 12L30 18C25 13 20 21 15 17S7 15 3 21Z' fill='%235fe0b0'/%3E"
           "%3Cpath d='M0 24L10 21L18 23L26 20L32 22L32 32L0 32Z' fill='%23e8f1f7'/%3E%3C/svg%3E")

# Symbole der Reiter (24×24, Linien in Textfarbe)
ICONS = {
    "lage": '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 12h7M9 16h7"/>',
    "rolle": '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4-6 8-6s7 2 8 6"/>',
    "plan": '<path d="M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3z"/><path d="M9 3v15M15 6v15"/>',
    "personen": ('<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.5 3.3-5.5 6.5-5.5s5.7 2 6.5 5.5"/>'
                 '<circle cx="17" cy="9" r="2.8"/><path d="M16 14.6c3 .2 4.9 2 5.5 5"/>'),
    "argus": '<rect x="3" y="4" width="18" height="7" rx="1.5"/><rect x="3" y="13" width="18" height="7" rx="1.5"/><path d="M7 7.5h.01M7 16.5h.01"/>',
}
TABS = [("lage", "Lage"), ("rolle", "Rolle"), ("plan", "Plan"), ("personen", "Personen"), ("argus", "ARGUS")]
PLAN_TITEL = {"nordlicht": "Grundriss Station Nordlicht", "kapfrost": "Grundriss Außencamp Kap Frost"}


def codes_and_roles():
    """Alle gültigen Codes und die Rollendaten für die Seite.

    Codes: [r, Nr] Rolle öffnen · [a, Nr, Anzahl] Rolle mit ARGUS (alte Server-Karten:
    aurora- = 17, argus- = 10) · [x, Anzahl] Ersatzcode für die geöffnete Rolle.
    """
    roles = {}
    codes = {}
    for r in ROLES:
        rid = str(r['n'])
        u = UPD[r['n']]
        roles[rid] = dict(name=r['name'], job=r['job'], st=r['station'], pub=r['public'], vahl=r['vahl'],
                          abend=r['abend'], orte=ABEND_ORTE[r['n']], weiss=r['weiss'], geh=r['geheimnis'],
                          ziel=r['ziel'], teile=[list(t) for t in u['teile']], uz=u['ziel'])
        if r['n'] in AUSSAGEN:
            roles[rid]['aus'] = AUSSAGEN[r['n']]
        word = r['code']
        codes[word] = ['r', rid]
        codes['aurora-' + word] = ['a', rid, 17]
        if r['n'] <= 10:
            codes['argus-' + word] = ['a', rid, 10]
    for b in BEOBACHTER:
        rid = str(b['n'])
        roles[rid] = dict(name=f"Beobachtung {besetzung.beob_kurz(b)}", job=b['thema'], st=b['station'], beob=1,
                          platz=besetzung.beob_platz(b), personen=b['personen'], fragen=b['fragen'],
                          abend=[], orte=[], teile=[[BEOB_UPD, None, None]], uz=BEOB_UPD_ZIEL, ziel=BEOB_ZIEL)
        codes[b['code']] = ['r', rid]
    for word, n in ERSATZ.items():
        codes[word] = ['x', n]
    return roles, codes


def tabbar():
    out = ""
    for key, label in TABS:
        out += (f'<button type="button" role="tab" id="t-{key}" data-tab="{key}" aria-controls="p-{key}" '
                f'aria-selected="false" tabindex="-1"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[key]}</svg>'
                f'<span>{label}</span></button>')
    return out


def plan_boxes():
    plans = build_plans.build()
    out = ""
    for key in ("nordlicht", "kapfrost"):
        svg = plans[key].replace("<svg ", f'<svg role="group" aria-label="{PLAN_TITEL[key]}" ', 1)
        out += f'<div class="planbox" id="pl-{key}" hidden>{svg}</div>'
    return out


def build(base_url):
    roles, codes = codes_and_roles()
    payload = json.dumps(dict(roles=roles, codes=codes, argus=ARGUS, raeume=RAEUME, argus_orte=ARGUS_ORTE,
                              schluss=SCHLUSS, schlussB=SCHLUSS_BEOB, auftrag=BEOB_AUFTRAG,
                              kf=besetzung.KAPFROST_AB, roll=besetzung.ROLLEN_MAX), ensure_ascii=False)
    enc = base64.b64encode(payload.encode('utf-8')).decode()[::-1]
    repl = {
        "%%FONT_FACES%%": FONT_FACES,
        "%%FAVICON%%": FAVICON,
        "%%BASE_URL%%": html.escape(base_url),
        "%%INTRO%%": html.escape(INTRO, quote=False),
        "%%RULES%%": "".join(f"<li{' data-kf' if i == FUNK_REGEL else ''}>{html.escape(x, quote=False)}</li>"
                             for i, x in enumerate(RULES)),
        "%%PLANS%%": plan_boxes(),
        "%%TABS%%": tabbar(),
        "%%ENC%%": enc,
    }
    out = TEMPLATE
    for k, v in repl.items():
        out = out.replace(k, v)
    assert "%%" not in out
    return out


def build_404(base_url):
    """Fehlerseite für Adressen, die es nicht gibt (Cloudflare liefert sie mit Status 404)."""
    out = NOT_FOUND
    for k, v in {"%%FONT_FACES%%": FONT_FACES, "%%FAVICON%%": FAVICON, "%%BASE_URL%%": html.escape(base_url)}.items():
        out = out.replace(k, v)
    return out


NOT_FOUND = r'''<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Adresse nicht gefunden · Station Nordlicht</title>
<meta name="robots" content="noindex">
<meta name="theme-color" content="#07131f">
<link rel="icon" href="%%FAVICON%%">
<style>
%%FONT_FACES%%
body{margin:0;min-height:100vh;display:grid;place-items:center;background:#07131f;color:#e8f1f7;font:18px/1.55 Barlow,system-ui,sans-serif;padding:24px;box-sizing:border-box}
main{max-width:520px}
h1{font:700 clamp(34px,8vw,48px)/1.05 "Barlow Condensed",Barlow,sans-serif;margin:0 0 12px}
p{margin:0 0 14px;color:#bfe3f2}
code{font-family:"IBM Plex Mono",monospace;background:#0e2235;border-radius:6px;padding:1px 6px;color:#e8f1f7;word-break:break-all}
a{display:inline-block;margin-top:8px;padding:12px 20px;border-radius:8px;background:#5fe0b0;color:#04211a;font-weight:600;text-decoration:none}
</style></head><body><main>
<h1>Diese Adresse gibt es nicht</h1>
<p>Bitte prüfe die Adresse oben in der Adresszeile: alles kleingeschrieben, ohne Leerzeichen und ohne Umlaute.</p>
<p>Angekommen bist du hier: <code id="u"></code></p>
<a href="%%BASE_URL%%">Zur Spielseite</a>
</main>
<script>document.getElementById('u').textContent=location.href</script>
</body></html>
'''


TEMPLATE = r'''<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Station Nordlicht</title>
<meta name="robots" content="noindex">
<meta name="theme-color" content="#07131f">
<link rel="canonical" href="%%BASE_URL%%">
<link rel="icon" href="%%FAVICON%%">
<style>
%%FONT_FACES%%
</style>
<style>
:root{color-scheme:dark;--bg:#07131f;--bg2:#0e2235;--ink:#e8f1f7;--mute:#9fb6c8;--ice:#bfe3f2;--aur:#5fe0b0;--sig:#ff7a3d;--line:#21405a;--tabh:64px}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 Barlow,system-ui,sans-serif;overflow-x:clip;padding-bottom:calc(var(--tabh) + 18px + env(safe-area-inset-bottom))}
h1,h2,h3,h4{font-family:"Barlow Condensed",Barlow,sans-serif;line-height:1.05;margin:0}
.w{max-width:760px;margin:0 auto;padding:0 18px 24px}
.pt{padding-top:22px}
.ph{font-size:34px;margin-bottom:6px}
.mute{color:var(--mute)}
button,input{font:inherit}
[hidden]{display:none!important}
:focus-visible{outline:3px solid var(--aur);outline-offset:2px}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}

/* Reiter unten */
.tabs{position:fixed;left:0;right:0;bottom:0;z-index:10;max-width:760px;margin:0 auto;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));
 background:rgba(9,24,38,.97);border-top:1px solid var(--line);padding:0 env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)}
@media (min-width:760px){.tabs{border:1px solid var(--line);border-bottom:0;border-radius:14px 14px 0 0}}
.tabs button{background:none;border:0;color:var(--mute);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;
 min-height:var(--tabh);padding:6px 0 4px;font-size:13px;font-weight:500;cursor:pointer;position:relative}
.tabs svg{width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.tabs button[aria-selected="true"]{color:var(--aur)}
.tabs button[aria-selected="true"]::before{content:"";position:absolute;top:0;left:25%;right:25%;height:3px;border-radius:0 0 3px 3px;background:var(--aur)}
.tabs button.neu::after{content:"";position:absolute;top:9px;left:calc(50% + 8px);width:10px;height:10px;border-radius:50%;background:var(--sig);box-shadow:0 0 0 2px var(--bg)}
.tabs button.ohne span{opacity:.75}

/* Lage */
.hero{position:relative;min-height:38vh;display:flex;align-items:flex-end;overflow:hidden}
.hero svg{position:absolute;inset:0;width:100%;height:100%}
.hero .t{position:relative;z-index:1;max-width:760px;margin:0 auto;width:100%;padding:0 18px 22px}
/* Lesbarkeit: dunkler Verlauf hinter Titel und Untertitel (sonst weiß auf Schnee) */
.hero::after{content:"";position:absolute;left:0;right:0;bottom:0;height:min(190px,60%);background:linear-gradient(rgba(7,19,31,0),rgba(7,19,31,.82) 55%,var(--bg));pointer-events:none}
.hero h1{font-size:clamp(40px,9vw,64px);letter-spacing:.01em}
.hero p{margin:.3em 0 0;color:var(--ice);font-size:18px}
.aur{animation:wave 9s ease-in-out infinite alternate;transform-origin:center}
@keyframes wave{to{transform:translateY(14px) scaleX(1.06);opacity:.75}}
.code{background:var(--bg2);border:1px solid var(--line);border-radius:12px;padding:18px;margin:-6px 0 22px;position:relative}
.code label{display:block;font-weight:600;margin-bottom:8px}
.code form{display:flex;gap:8px;flex-wrap:wrap}
.code input{flex:1 1 200px;font-size:18px;padding:12px 14px;border-radius:8px;border:1px solid var(--line);background:#04101b;color:var(--ink)}
.code button,.btn{padding:12px 20px;border-radius:8px;border:0;background:var(--aur);color:#04211a;font-weight:600;min-height:48px;cursor:pointer}
.err{color:var(--sig);margin:8px 0 0;min-height:1.2em}
.aktiv{margin:10px 0 0}
.link{background:none;border:0;padding:0;color:var(--aur);text-decoration:underline;text-underline-offset:3px;cursor:pointer;font-weight:600}
.brief{border-left:4px solid var(--aur);padding:2px 0 2px 16px;margin:0 0 18px}
.brief h2{font-size:26px;margin-bottom:6px}
details{background:var(--bg2);border-radius:10px;padding:12px 16px;margin-bottom:22px}
summary{cursor:pointer;font-weight:600}
details ul{margin:10px 0 0;padding-left:20px}

/* Rolle */
.tag{display:inline-block;background:var(--aur);color:#04211a;font-weight:600;border-radius:999px;padding:2px 12px;font-size:14px}
.tag.kf{background:var(--ice)}
.role h2{font-size:clamp(36px,8vw,52px);margin:10px 0 2px}
.role .job{color:var(--ice);font-size:20px;margin:0 0 18px}
.blk{border-top:1px solid var(--line);padding:16px 0}
.blk h3{font-size:22px;color:var(--ice);margin-bottom:6px}
.blk p{margin:0;white-space:pre-line}
.tl{list-style:none;margin:0;padding:0}
.tl li{display:grid;grid-template-columns:7.2em minmax(0,1fr);gap:10px;padding:6px 0;border-bottom:1px dashed var(--line)}
.tl b{font-family:"IBM Plex Mono",monospace;font-weight:500;color:var(--aur);font-size:15px}
.secret{background:#2a1408;border:2px solid var(--sig);border-radius:12px;padding:16px;margin:8px 0}
.secret h3{color:var(--sig)}
.goal{background:#0b2a22;border:2px solid var(--aur);border-radius:12px;padding:16px;margin:8px 0}
.goal h3{color:var(--aur)}
.hint{color:var(--mute);font-size:15px;margin-top:20px}
.leer{background:var(--bg2);border:1px dashed var(--line);border-radius:12px;padding:18px}
.leer h2{font-size:30px;margin-bottom:8px}
.wo{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}
.chip{display:inline-flex;align-items:center;gap:5px;font-size:14px;line-height:1.2;background:#0b2a3a;border:1px solid #2c5a78;color:var(--ice);
 border-radius:999px;padding:4px 11px 4px 8px;min-height:32px;cursor:pointer}
.chip svg{width:13px;height:13px;fill:none;stroke:currentColor;stroke-width:2.2}

/* Plan */
.seg{display:flex;gap:6px;margin:10px 0 8px}
.seg button{flex:1;padding:10px 8px;min-height:44px;border-radius:10px;border:1px solid var(--line);background:var(--bg2);color:var(--ice);font-weight:600;cursor:pointer}
.seg button[aria-pressed="true"]{background:var(--ice);color:#07131f;border-color:var(--ice)}
.leg{display:flex;flex-wrap:wrap;gap:6px 16px;margin:0 0 8px;color:var(--mute);font-size:14px}
.leg i{display:inline-block;width:14px;height:14px;border-radius:50%;vertical-align:-2px;margin-right:5px}
.leg .own{background:var(--aur)}.leg .arg{background:var(--sig)}
.planbox{overflow-x:auto;overscroll-behavior-x:contain;border-radius:12px;background:#eef5f9;border:1px solid var(--line)}
.planbox svg{display:block;width:100%;height:auto;font-family:Barlow,"DejaVu Sans",sans-serif;user-select:none;-webkit-user-select:none}
@media (max-width:760px){.planbox{margin:0 -18px;border-radius:0;border-left:0;border-right:0}.planbox svg{width:820px}}
.planbox svg *{pointer-events:none}
.planbox svg [data-raum],.planbox svg [data-raum] *{pointer-events:auto;cursor:pointer}
.planbox svg [data-raum]:focus{outline:none}
.planbox svg [data-raum]:focus-visible{outline:3px solid #0b7a5a}
.ov .hl{fill:rgba(95,224,176,.28);stroke:#0f9a72;stroke-width:4}
.ov .mk circle{stroke:#07131f;stroke-width:2}
.ov .mk.own circle{fill:#5fe0b0}.ov .mk.arg circle{fill:#ff7a3d}
.ov .mk text{font:700 13px Barlow,sans-serif;fill:#07131f;text-anchor:middle}
.wisch{color:var(--mute);font-size:14px;margin:6px 0 0}
@media (min-width:761px){.wisch{display:none}}
.raum{background:var(--bg2);border:1px solid var(--line);border-radius:12px;padding:16px;margin-top:14px;scroll-margin-bottom:calc(var(--tabh) + 20px)}
.raum h3{font-size:28px}
.raum h4{font-size:19px;color:var(--ice);margin:14px 0 4px}
.raum .ort{margin:2px 0 0;color:var(--mute)}
.raum .inf{display:flex;flex-wrap:wrap;gap:6px;list-style:none;padding:0;margin:10px 0 0}
.raum .inf li{background:#04101b;border:1px solid var(--line);border-radius:8px;padding:2px 10px;font-size:15px}
.raum .bew{list-style:none;padding:0;margin:0}
.du{display:inline-block;background:var(--aur);color:#04211a;border-radius:999px;padding:0 8px;font:600 13px/1.5 Barlow,sans-serif;vertical-align:2px}
h4.sigc{color:var(--sig)}

/* Personen */
.grp{font-size:26px;margin:22px 0 6px;color:var(--ice)}
.ppl{display:grid;gap:10px}
@media (min-width:620px){.ppl{grid-template-columns:1fr 1fr}}
.pc{background:var(--bg2);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.pc.me{border:2px solid var(--aur)}
.pc h4{font-size:24px}
.pc .job{color:var(--ice);margin:2px 0 8px}
.pc p{margin:0}
.pc .home{margin-top:10px}
.pc.fehlt{border-style:dashed;background:transparent}
.pc.fehlt h4,.pc.fehlt .job{color:var(--mute)}
.pc .nicht{display:inline-block;margin:0 0 8px;font-size:14px;font-weight:600;color:var(--mute);border:1px solid var(--line);border-radius:999px;padding:0 10px}
.pc .aus{margin-top:10px;border-left:3px solid var(--ice);padding-left:12px}
.pc .aus h5{margin:0 0 2px;font-size:15px;color:var(--ice)}
.tag.beob{background:#f2c46b}
.warn{background:#2a1408;border:2px solid var(--sig);border-radius:12px;padding:14px 16px;margin:0 0 14px}
.warn h3{color:var(--sig);margin:0 0 4px}
.fragen{margin:0;padding-left:1.2em}.fragen li{margin:4px 0}
.wer{list-style:none;margin:0;padding:0;display:grid;gap:4px}.wer small{color:var(--mute)}

/* ARGUS */
.srv{background:#020a12;border:2px solid var(--sig);border-radius:12px;padding:18px}
.srv h2{font-size:32px;color:var(--sig);margin-bottom:10px}
.log{font-family:"IBM Plex Mono",monospace;font-size:14px;list-style:none;padding:0;margin:0 0 14px}
.log li{display:grid;grid-template-columns:7.5em minmax(0,1fr);gap:10px;padding:5px 0;border-bottom:1px solid #12283b}
.log b{color:var(--sig);font-weight:500}
.log .wo{font-family:Barlow,sans-serif}
.end{margin-top:22px;padding:16px;border-radius:12px;background:var(--bg2);font-weight:600}
.off{background:#020a12;border:1px dashed var(--sig);border-radius:12px;padding:18px}
.off h2{font-size:30px;color:var(--sig);margin-bottom:8px}
/* Hinweis, sobald ARGUS freigeschaltet wird */
.toast{position:fixed;left:12px;right:12px;bottom:calc(var(--tabh) + 12px + env(safe-area-inset-bottom));z-index:11;max-width:736px;margin:0 auto;
 display:flex;align-items:center;justify-content:space-between;gap:12px;background:#2a1408;border:2px solid var(--sig);border-radius:12px;padding:12px 14px;box-shadow:0 8px 30px rgba(0,0,0,.55)}
.toast b{display:block;color:var(--sig);font:700 22px/1.1 "Barlow Condensed",Barlow,sans-serif}
.toast button{flex:none;padding:10px 16px;min-height:44px;border-radius:8px;border:0;background:var(--sig);color:#20100a;font-weight:600;cursor:pointer}
.toast span{display:block}
/* Leiste oben: Funkfenster offen, Spielende */
.lbar{position:fixed;left:0;right:0;top:0;z-index:12;max-width:760px;margin:0 auto;display:grid;gap:1px}
.lbar>*{display:block;width:100%;border:0;margin:0;text-align:left;font:600 17px/1.3 Barlow,sans-serif;padding:calc(10px + env(safe-area-inset-top)) 16px 10px}
.lbar>*+*{padding-top:10px}
.lbar button{cursor:pointer}
.lbar .funk{background:var(--aur);color:#04211a;animation:puls 1.1s ease-in-out infinite alternate}
.lbar .ende{background:var(--sig);color:#20100a}
.lbar b{font:700 20px/1.1 "Barlow Condensed",Barlow,sans-serif;margin-right:6px}
@keyframes puls{to{filter:brightness(1.15)}}
@media (prefers-reduced-motion:reduce){.lbar .funk{animation:none}}
body.mitbar{padding-top:var(--barh,0px)}
/* Nachrichten und Spielende in der Rolle */
.msgs{background:#0b2233;border:2px solid var(--ice);border-radius:12px;padding:14px 16px;margin:0 0 16px}
.msgs h3{font-size:24px;color:var(--ice);margin-bottom:6px}
.msgs ul{list-style:none;padding:0;margin:0}
.msgs li{padding:8px 0;border-top:1px solid var(--line)}
.msgs li:first-child{border-top:0}
.msgs small{display:block;color:var(--mute);font-size:14px}
.msgs p{margin:2px 0 0;white-space:pre-line}
.msgs li.neu p{font-weight:600}
.endbox{background:#2a1408;border:2px solid var(--sig);border-radius:12px;padding:16px;margin:0 0 16px}
.endbox h3{font-size:26px;color:var(--sig);margin-bottom:6px}
.endbox p{margin:0;font-weight:600}
</style></head><body>

<main>
<div id="p-lage" role="tabpanel" aria-labelledby="t-lage">
<header class="hero">
<svg viewBox="0 0 800 420" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#03080f"/><stop offset="1" stop-color="#0e2235"/></linearGradient>
<linearGradient id="a1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5fe0b0" stop-opacity="0"/><stop offset=".55" stop-color="#5fe0b0" stop-opacity=".55"/><stop offset="1" stop-color="#3aa6c9" stop-opacity="0"/></linearGradient></defs>
<rect width="800" height="420" fill="url(#sky)"/>
<g fill="#fff" opacity=".7"><circle cx="60" cy="40" r="1.2"/><circle cx="190" cy="80" r="1"/><circle cx="320" cy="30" r="1.4"/><circle cx="470" cy="60" r="1"/><circle cx="600" cy="25" r="1.3"/><circle cx="720" cy="70" r="1"/><circle cx="760" cy="140" r="1.1"/><circle cx="110" cy="150" r="1"/></g>
<path class="aur" d="M-20 170 C120 60 260 210 400 110 S640 40 820 150 L820 250 C640 150 520 260 400 200 S140 170 -20 270Z" fill="url(#a1)"/>
<path d="M0 330 L140 300 L260 318 L420 292 L560 312 L700 296 L800 308 L800 420 L0 420Z" fill="#c9dce8"/>
<path d="M0 352 L800 340 L800 420 L0 420Z" fill="#e8f1f7"/>
<g transform="translate(250 250)">
<rect x="0" y="40" width="300" height="52" rx="4" fill="#1b3a52"/>
<rect x="40" y="18" width="110" height="30" rx="3" fill="#24506f"/>
<g fill="#ffd27a"><rect x="14" y="56" width="22" height="12"/><rect x="60" y="56" width="22" height="12"/><rect x="200" y="56" width="22" height="12"/><rect x="250" y="56" width="22" height="12"/><rect x="60" y="26" width="18" height="10"/></g>
<rect x="104" y="56" width="22" height="12" fill="#ff7a3d"/>
<line x1="230" y1="40" x2="230" y2="-30" stroke="#9fb6c8" stroke-width="3"/><circle cx="230" cy="-34" r="4" fill="#ff7a3d"/>
<rect x="-6" y="88" width="312" height="10" fill="#e8f1f7"/>
</g>
</svg>
<div class="t"><h1>Station Nordlicht</h1><p>Tod im Eis · Antarktis, 15. Juni, 07:30 Uhr</p></div>
</header>
<div class="w">
<section class="code">
<label for="c">Dein Code (steht auf deiner Karte)</label>
<form id="f"><input id="c" autocomplete="off" autocapitalize="none" spellcheck="false" placeholder="z. B. wort-wort"><button>Öffnen</button></form>
<p class="err" id="e" role="status"></p>
<p class="aktiv" id="aktiv" hidden></p>
</section>
<section class="brief"><h2>Lagebericht der Leitstelle</h2><p>%%INTRO%%</p></section>
<details><summary>Spielregeln</summary><ul>%%RULES%%</ul></details>
</div>
</div>

<div id="p-rolle" role="tabpanel" aria-labelledby="t-rolle" hidden><div class="w pt" id="rolle-in" aria-live="polite"></div></div>

<div id="p-plan" role="tabpanel" aria-labelledby="t-plan" hidden><div class="w pt">
<h2 class="ph">Grundriss</h2>
<div class="seg" role="group" aria-label="Plan wählen"><button type="button" id="sw-nordlicht" data-plan="nordlicht" aria-pressed="true">Station Nordlicht</button><button type="button" id="sw-kapfrost" data-plan="kapfrost" aria-pressed="false">Kap Frost</button></div>
<p class="leg" id="leg"></p>
%%PLANS%%
<p class="wisch">Plan seitlich wischen, mit zwei Fingern zoomen.</p>
<section class="raum" id="raum" aria-live="polite"></section>
</div></div>

<div id="p-personen" role="tabpanel" aria-labelledby="t-personen" hidden><div class="w pt">
<h2 class="ph">Personen</h2>
<p class="mute">Das wissen alle über alle.</p>
<div id="ppl"></div>
</div></div>

<div id="p-argus" role="tabpanel" aria-labelledby="t-argus" hidden><div class="w pt" id="argus-in" aria-live="polite"></div></div>
</main>

<div class="lbar" id="lbar" role="status" aria-live="polite"></div>
<div class="toast" id="toast" role="status" hidden><div><b id="toast-t">ARGUS ist wieder online</b><span id="toast-x">Neue Infos für dich</span></div><button type="button" id="toast-go" data-tab="argus">Ansehen</button></div>
<nav class="tabs" role="tablist" aria-label="Bereiche">%%TABS%%</nav>

<script>
{
const D=JSON.parse(new TextDecoder().decode(Uint8Array.from(atob("%%ENC%%".split("").reverse().join("")),c=>c.charCodeAt(0))));
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const $=id=>document.getElementById(id);
const TABS=['lage','rolle','plan','personen','argus'];
const PLAN_VON={'Nordlicht':'nordlicht','Kap Frost':'kapfrost'};
const PIN='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-6-5.6-6-10.5a6 6 0 0 1 12 0C18 15.4 12 21 12 21z"/><circle cx="12" cy="10.5" r="2.2"/></svg>';
const err=$('e'),inp=$('c'),RUHIG=matchMedia('(prefers-reduced-motion: reduce)').matches;
// r Rolle · u ARGUS frei · live: ARGUS live freigeschaltet (sonst per Code) · sa ARGUS gesehen
// n Anzahl der Mitspielenden (8–25) · nl Anzahl kommt vom Server (sonst aus einem Code)
// funk Funkfenster offen · ende Spielende · es Spielende gesehen
// nm Nachrichten an mich · nk höchste bekannte Nummer · ng höchste gelesene Nummer
const st={r:null,u:null,n:null,nl:false,live:false,t:'lage',p:null,raum:null,sa:false,funk:false,ende:false,es:false,nm:[],nk:0,ng:0};
function save(){try{sessionStorage.setItem('nordlicht',JSON.stringify(st))}catch(x){}}

const chips=ids=>ids&&ids.length?'<span class="wo">'+ids.filter(id=>D.raeume[id]).map(id=>
 `<button type="button" class="chip" data-go="${id}">${PIN}${esc(D.raeume[id].name)}</button>`).join('')+'</span>':'';
// Bausteine des Updates, die bei n Mitspielenden gelten (wie update_text in src/besetzung.py)
const upd=(R,n)=>R.teile.filter(t=>(t[1]==null||n>=t[1])&&(t[2]==null||n<=t[2])).map(t=>t[0]).join('').trim();
const dabei=nr=>!st.n||+nr<=st.n;          // spielt diese Nummer heute mit? (unbekannt = ja)
const beob=()=>!!(st.r&&D.roles[st.r].beob);
const schluss=()=>beob()?D.schlussB:D.schluss;
const zeilen=(list,orte)=>list.map((a,i)=>`<li><b>${esc(a[0])}</b><span>${esc(a[1])}${orte?chips(orte[i]):''}</span></li>`).join('');

function renderBeob(R){
 const wer=R.personen.map(n=>{const P=D.roles[n];return `<li><b>${esc(P.name)}</b> · ${esc(P.job)}${dabei(n)?'':' <small>(spielt heute nicht mit)</small>'}</li>`}).join('');
 return `<article class="role" id="rolle"><span class="tag beob">Ethik-Beobachtung</span>
 <h2>${esc(R.name)}</h2><p class="job">${esc(R.job)}</p>
 <div class="blk"><h3>Dein Auftrag</h3><p>${esc(D.auftrag)} Du sitzt ${esc(R.platz)}.</p></div>
 <div class="blk"><h3>Wen du beobachtest</h3><ul class="wer">${wer}</ul></div>
 <div class="blk"><h3>Darauf achtest du</h3><ul class="fragen">${R.fragen.map(f=>`<li>${esc(f)}</li>`).join('')}</ul></div>
 <div class="goal"><h3>Am Ende</h3><p>${esc(R.ziel)}</p></div></article>
 <p class="hint">Tipp: Schreib mit, sobald es losgeht. Uhrzeit und wörtliche Zitate helfen in der Diskussion.</p>`;
}
function renderRolle(){
 const el=$('rolle-in');
 if(!st.r){el.innerHTML=`<section class="leer"><h2>Noch keine Rolle</h2><p>Scanne den QR-Code auf deiner Rollenkarte oder gib den Code ein.</p>
  <p><button type="button" class="btn" id="zumcode">Code eingeben</button></p>
  <p class="mute">Lagebericht, Plan und Personen kannst du dir schon ansehen.</p></section>`;return}
 const R=D.roles[st.r];
 const warn=dabei(st.r)?'':`<section class="warn" id="warn"><h3>Diese Karte wird heute nicht gebraucht</h3><p>Heute spielen ${st.n} Personen mit, diese Karte kommt erst ab ${+st.r} Personen dazu. Bitte gib die Karte zurück und sag Bescheid.</p></section>`;
 if(R.beob){el.innerHTML=warn+oben()+renderBeob(R);return}
 el.innerHTML=warn+oben()+`<article class="role" id="rolle"><span class="tag ${R.st==='Kap Frost'?'kf':''}">${R.st==='Kap Frost'?'Außencamp Kap Frost':'Station Nordlicht'}</span>
 <h2>${esc(R.name)}</h2><p class="job">${esc(R.job)}</p>
 <div class="blk"><h3>Das wissen alle über dich</h3><p>${esc(R.pub)}</p></div>
 <div class="blk"><h3>Du und Vahl</h3><p>${esc(R.vahl)}</p></div>
 <div class="blk"><h3>Dein gestriger Abend</h3><ul class="tl">${zeilen(R.abend,R.orte)}</ul></div>
 <div class="blk"><h3>Was du gesehen und gehört hast</h3><p>${esc(R.weiss)}</p></div>
 <div class="secret"><h3>Dein Geheimnis</h3><p>${esc(R.geh)}</p></div>
 <div class="goal"><h3>Dein Ziel</h3><p>${esc(R.ziel)}</p></div></article>
 <p class="hint">Tipp: Lies dir alles in Ruhe durch und präge dir deine Zeiten ein. Den Bildschirm zeigst du niemandem.</p>`;
}

const AN={alle:'an alle',nordlicht:'an Station Nordlicht',kapfrost:'an Kap Frost',beobachter:'an die Beobachtung'};
const uhr=t=>new Date(t).toLocaleTimeString('de-DE',{hour:'2-digit',minute:'2-digit'})+' Uhr';
function oben(){
 let h='';
 if(st.ende)h+=`<section class="endbox" id="ende"><h3>Spielende</h3><p>${esc(schluss())}</p></section>`;
 if(st.nm.length)h+=`<section class="msgs" id="msgs"><h3>Nachrichten</h3><ul>`+st.nm.slice().reverse().map(m=>
  `<li class="${m.id>st.ng?'neu':''}"><small>${uhr(m.zeit)} · ${AN[m.an]||'nur an dich'}</small><p>${esc(m.text)}</p></li>`).join('')+'</ul></section>';
 return h;
}

function renderArgus(){
 const el=$('argus-in');
 if(!(st.r&&st.u)){el.innerHTML=`<section class="off"><h2>ARGUS ist offline</h2><p>Der Stationsserver ist heute Morgen ausgefallen. Sobald er wieder hochfährt, erscheinen hier seine Daten.</p></section>`
  +(st.r?`<p class="hint">Kein Netz auf deinem Handy? Dann bekommst du einen Code. <button type="button" class="link" id="zumcode">Code eingeben</button></p>`:'');return}
 const R=D.roles[st.r],txt=upd(R,st.n||17);
 el.innerHTML=`<section class="srv" id="server"><h2>ARGUS ist wieder online</h2>
 <ul class="log">${zeilen(D.argus,D.argus_orte)}</ul>
 <div class="blk"><h3>Neu ${R.beob?'für dich':'nur für dich'}</h3><p>${esc(txt)}</p></div>
 <div class="goal"><h3>${R.beob?'Darauf achtest du jetzt':'Dein neues Ziel'}</h3><p>${esc(R.uz)}</p></div></section>
 <p class="end">${esc(schluss())}</p>`;
}

function zuhause(n){return Object.keys(D.raeume).find(id=>D.raeume[id].bewohner.includes(n))}
function renderPersonen(){
 let h='';
 for(const [s,titel] of [['Nordlicht','Station Nordlicht'],['Kap Frost','Außencamp Kap Frost']]){
  h+=`<h3 class="grp">${titel}</h3>`;
  if(s==='Kap Frost')h+=!st.n?'<p class="mute">Das Außencamp spielt nur mit, wenn ihr mehr als zehn seid. Je nach Gruppengröße sind nicht alle Rollen besetzt.</p>'
   :st.n<D.kf?'<p class="mute">Heute spielt das Außencamp nicht mit. Es liegt 12 km entfernt; Funkkontakt gibt es keinen.</p>'
   :`<p class="mute">Heute sind ${Math.min(st.n,D.roll)-D.kf+1} von 7 Rollen im Außencamp besetzt.</p>`;
  else if(st.n&&st.n<10)h+='<p class="mute">Wer heute nicht mitspielt, war trotzdem auf der Station. Seine Aussage steht auf seiner Karte.</p>';
  h+='<div class="ppl">'+Object.keys(D.roles).filter(k=>D.roles[k].st===s&&!D.roles[k].beob).map(k=>{
   const P=D.roles[k],home=zuhause(+k),me=k===st.r,da=dabei(k);
   return `<article class="pc${me?' me':''}${da?'':' fehlt'}" data-person="${k}"><h4>${esc(P.name)}${me?' <span class="du">du</span>':''}</h4><p class="job">${esc(P.job)}</p>
    ${da?'':'<p class="nicht">Spielt heute nicht mit</p>'}
    <p>${esc(P.pub)}</p>${home?`<p class="home">${chips([home])}</p>`:''}${!da&&P.aus?`<div class="aus"><h5>Aussage</h5><p>${esc(P.aus)}</p></div>`:''}</article>`}).join('')+'</div>';
 }
 $('ppl').innerHTML=h;
}

function renderLage(){
 const a=$('aktiv'),fr=document.querySelector('[data-kf]');
 if(fr)fr.hidden=!!(st.n&&st.n<D.kf);
 a.hidden=!st.r;
 if(st.r)a.innerHTML=`Geöffnet: <b>${esc(D.roles[st.r].name)}</b> · <button type="button" class="link" data-tab="rolle">zur Rolle</button>`;
}

function badges(){
 $('t-argus').classList.toggle('neu',!!(st.r&&st.u&&!st.sa));
 $('t-rolle').classList.toggle('neu',!!(st.r&&((st.ende&&!st.es)||st.nm.some(m=>m.id>st.ng))));
 $('t-rolle').classList.toggle('ohne',!st.r);
}
function leiste(){
 const b=$('lbar');let h='';
 if(st.r&&st.funk)h+='<p class="funk" id="funk"><b>Funkfenster offen</b>Nordlicht und Kap Frost dürfen jetzt miteinander sprechen.</p>';
 if(st.r&&st.ende)h+=`<button type="button" class="ende" data-tab="rolle"><b>Spielende</b>${beob()?'Ergänze deinen Beobachtungsbogen.':'Schreib deine Antwort zur Schuldfrage auf.'}</button>`;
 if(b.innerHTML!==h)b.innerHTML=h;
 document.body.classList.toggle('mitbar',!!h);
 document.body.style.setProperty('--barh',b.offsetHeight+'px');
}
const summ=()=>{try{navigator.vibrate&&navigator.vibrate([120,80,120])}catch(x){}};
function toast(titel,text,tab){$('toast-t').textContent=titel;$('toast-x').textContent=text;$('toast-go').setAttribute('data-tab',tab);$('toast').hidden=false;summ()}

/* ---------- Plan ---------- */
function planKey(){return st.p||(st.r?PLAN_VON[D.roles[st.r].st]:'nordlicht')}
function zaehle(listen){const z={};listen.forEach(o=>o&&new Set(o).forEach(id=>z[id]=(z[id]||0)+1));return z}
function drawPlan(){
 const key=planKey();
 for(const k of ['nordlicht','kapfrost']){$('pl-'+k).hidden=k!==key;$('sw-'+k).setAttribute('aria-pressed',String(k===key))}
 const svg=$('pl-'+key).querySelector('svg');
 let ov=svg.querySelector('.ov');
 if(!ov){ov=document.createElementNS('http://www.w3.org/2000/svg','g');ov.setAttribute('class','ov');svg.appendChild(ov)}
 const own=st.r?zaehle(D.roles[st.r].orte):{},arg=st.r&&st.u?zaehle(D.argus_orte):{};
 const mk=(x,y,n,c)=>`<g class="mk ${c}"><circle cx="${x}" cy="${y}" r="12"/><text x="${x}" y="${y+4.5}">${n}</text></g>`;
 let s='';
 svg.querySelectorAll('[data-raum]').forEach(el=>{
  const id=el.getAttribute('data-raum');
  if(id!==st.raum&&!own[id]&&!arg[id])return;
  const b=el.getBBox();
  if(id===st.raum)s=`<rect class="hl" x="${b.x-2}" y="${b.y-2}" width="${b.width+4}" height="${b.height+4}" rx="4"/>`+s;
  if(own[id])s+=mk(b.x+14,b.y+14,own[id],'own');
  if(arg[id])s+=mk(b.x+b.width-14,b.y+14,arg[id],'arg');
 });
 ov.innerHTML=s;
 let leg='';
 if(st.r&&!beob())leg+='<span><i class="own"></i>deine Einträge</span>';
 if(st.r&&st.u)leg+='<span><i class="arg"></i>ARGUS-Protokoll</span>';
 $('leg').innerHTML=leg||'<span>Tippe auf einen Raum.</span>';
 renderRaum();
}
function renderRaum(){
 const el=$('raum'),id=st.raum,A=id&&D.raeume[id];
 if(!A||PLAN_VON[A.station]!==planKey()){el.innerHTML='<p class="mute">Tippe auf einen Raum, einen Flur oder den Außenbereich.</p>';return}
 let h=`<h3>${esc(A.name)}</h3><p class="ort">${A.station==='Kap Frost'?'Außencamp Kap Frost':'Station Nordlicht'}${A.trakt?' · '+esc(A.trakt):''}</p>`;
 if(A.info.length)h+=`<ul class="inf">${A.info.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`;
 if(A.bewohner.length)h+=`<h4>Wohnt hier</h4><ul class="bew">${A.bewohner.map(n=>{const P=D.roles[n];
  return `<li><b>${esc(P.name)}</b> · ${esc(P.job)}${String(n)===st.r?' <span class="du">du</span>':''}${dabei(n)?'':' <small class="mute">(spielt heute nicht mit)</small>'}</li>`}).join('')}</ul>`;
 if(st.r&&!beob()){
  const R=D.roles[st.r],z=R.abend.filter((a,i)=>R.orte[i]&&R.orte[i].includes(id));
  h+='<h4>Deine Einträge hier</h4>'+(z.length?`<ul class="tl">${zeilen(z)}</ul>`:'<p class="mute">Keiner deiner Einträge spielt hier.</p>');
 }else if(!st.r)h+='<p class="mute">Mit deiner Rolle siehst du hier auch deine eigenen Zeiten.</p>';
 if(st.r&&st.u){const z=D.argus.filter((a,i)=>D.argus_orte[i].includes(id));
  if(z.length)h+=`<h4 class="sigc">ARGUS-Protokoll</h4><ul class="log">${zeilen(z)}</ul>`}
 el.innerHTML=h;
}
function zeigeRaum(id){
 const box=$('pl-'+planKey()),el=box.querySelector(`[data-raum="${id}"]`);
 if(!el)return;
 const b=el.getBBox(),k=box.querySelector('svg').clientWidth/1000;
 box.scrollLeft=Math.max(0,(b.x+b.width/2)*k-box.clientWidth/2);
}
function waehle(id,vonAussen){
 if(!D.raeume[id])return;
 st.raum=id;st.p=PLAN_VON[D.raeume[id].station];save();
 if(vonAussen){show('plan');zeigeRaum(id)}else drawPlan();
 const r=$('raum').getBoundingClientRect(),unten=innerHeight-90;
 if(r.top>unten-60)scrollBy({top:r.top-unten+120,behavior:vonAussen||RUHIG?'auto':'smooth'});
}

/* ---------- Reiter ---------- */
function show(t,ohneScroll){
 if(!TABS.includes(t))t='lage';
 st.t=t;
 if(t==='argus'&&st.r&&st.u)st.sa=true;
 if(t==='rolle'&&st.r){st.ng=st.nk;st.es=st.ende}
 if($('toast-go').getAttribute('data-tab')===t)$('toast').hidden=true;
 TABS.forEach(k=>{$('p-'+k).hidden=k!==t;const b=$('t-'+k);b.setAttribute('aria-selected',String(k===t));b.tabIndex=k===t?0:-1});
 save();badges();
 if(t==='plan')drawPlan();
 if(!ohneScroll)scrollTo(0,0);
}
function render(){renderLage();renderRolle();renderArgus();renderPersonen();badges();leiste();if(st.t==='plan'&&!$('p-plan').hidden)drawPlan()}

function use(raw,start){
 // Handys machen aus Bindestrichen gern Gedankenstriche (–, —) oder Leerzeichen: alles wird zu "-".
 const c=String(raw||'').trim().toLowerCase().replace(/^#/,'').replace(/[\s_.‐-―−]+/g,'-').replace(/-+/g,'-').replace(/^-|-$/g,'');
 if(!c)return;
 const m=D.codes[c];
 if(!m){err.textContent='Diesen Code gibt es nicht. Prüfe die Schreibweise auf deiner Karte.';show('lage');frage();return}
 if(m[0]==='x'){  // gemeinsamer Ersatzcode: schaltet ARGUS für die geöffnete Rolle frei
  if(!st.r){err.textContent='Öffne zuerst deine Rolle mit dem Code auf deiner Karte, dann gib diesen Code ein.';show('lage');return}
  err.textContent='';const n=st.nl?st.n:m[1];
  if(!st.u||st.n!==n)st.sa=false;
  st.u=true;st.n=n;st.live=false;save();render();inp.value='';show('argus');frage();return;
 }
 err.textContent='';
 const vorher=[st.r,st.u,st.n].join();
 if(m[0]==='r'){if(st.r!==m[1]){st.u=null;st.live=false;st.p=null;st.sa=false;st.nm=[]}st.r=m[1]}
 else{const n=st.nl?st.n:m[2];if(st.r!==m[1]||!st.u||st.n!==n){st.sa=false;st.p=null}st.r=m[1];st.u=true;st.n=n;st.live=false}
 save();render();inp.value='';
 // Neu laden mit demselben Code in der Adresse: im zuletzt offenen Reiter bleiben
 if(start&&vorher===[st.r,st.u,st.n].join())show(st.t,true);
 else show(m[0]==='r'?'rolle':'argus');
 frage();
}

/* ---------- Live: Spielstand vom Server ---------- */
// Fragt /api/stand (src/worker.js) alle 5 s ab, solange die Seite sichtbar ist und eine Rolle offen ist.
let warte=null;
function anwenden(s){
 if(!st.r||!s)return;
 const vorher=JSON.stringify([st.u,st.n,st.live,st.funk,st.ende,st.nm]),aufRolle=st.t==='rolle';
 let hinweis=null;
 // Anzahl der Mitspielenden
 if(Number.isInteger(s.anzahl)){st.n=s.anzahl;st.nl=true}else if(st.nl){st.n=null;st.nl=false}
 // ARGUS
 if(s.argus===true){
  if(!(st.u&&st.live)){
   const neu=!st.u;st.u=true;st.live=true;
   if(neu){st.sa=st.t==='argus';if(!st.sa)hinweis=['ARGUS ist wieder online','Neue Infos für dich','argus']}
  }
 }else if(st.live){st.u=null;st.live=false;st.sa=false}
 // Funkfenster
 if(s.funk&&!st.funk)summ();
 st.funk=!!s.funk;
 // Nachrichten an alle, an die eigene Station oder an die eigene Rolle
 const gruppe=PLAN_VON[D.roles[st.r].st];
 st.nm=(s.nachrichten||[]).filter(m=>m.an==='alle'||m.an===gruppe||m.an===st.r||(m.an==='beobachter'&&beob()));
 const neueste=st.nm.reduce((a,m)=>Math.max(a,m.id),0);
 if(neueste>st.nk){
  const m=st.nm.find(x=>x.id===neueste);
  if(aufRolle)summ();else hinweis=['Neue Nachricht',m.text.length>90?m.text.slice(0,88)+' …':m.text,'rolle'];
 }
 st.nk=Math.max(st.nk,neueste);
 // Spielende
 if(s.ende&&!st.ende){st.es=false;if(aufRolle)summ();else hinweis=['Spielende',beob()?'Ergänze deinen Beobachtungsbogen.':'Wer trägt Schuld an Vahls Tod? Schreib deine Antwort auf.','rolle']}
 st.ende=!!s.ende;if(!st.ende)st.es=false;
 if(!hinweis&&JSON.stringify([st.u,st.n,st.live,st.funk,st.ende,st.nm])===vorher)return;
 render();
 if(aufRolle){st.ng=st.nk;st.es=st.ende;badges()}  // gerade sichtbar = gelesen (neue bleiben bis zum nächsten Mal fett)
 save();
 if(hinweis)toast(...hinweis);
 else if(!st.u&&$('toast-go').getAttribute('data-tab')==='argus')$('toast').hidden=true;  // ARGUS zurückgenommen
}
async function frage(){
 clearTimeout(warte);
 if(st.r&&!document.hidden&&navigator.onLine!==false){try{const r=await fetch('api/stand',{cache:'no-store'});if(r.ok)anwenden(await r.json())}catch(x){}}
 warte=setTimeout(frage,5000);
}
document.addEventListener('visibilitychange',()=>{if(!document.hidden)frage()});
addEventListener('online',frage);

$('f').addEventListener('submit',e=>{e.preventDefault();use(inp.value)});
document.addEventListener('click',e=>{
 const go=e.target.closest('[data-go]');if(go){waehle(go.getAttribute('data-go'),true);return}
 const tab=e.target.closest('[data-tab]');if(tab){show(tab.getAttribute('data-tab'));return}
 const pl=e.target.closest('[data-plan]');if(pl){st.p=pl.getAttribute('data-plan');save();drawPlan();return}
 if(e.target.closest('#zumcode')){show('lage');inp.focus();return}
 const raum=e.target.closest('.planbox [data-raum]');if(raum)waehle(raum.getAttribute('data-raum'),false);
});
$('t-lage').parentNode.addEventListener('keydown',e=>{
 const i=TABS.indexOf(st.t),d={ArrowRight:1,ArrowLeft:-1}[e.key];
 if(!d)return;e.preventDefault();const t=TABS[(i+d+TABS.length)%TABS.length];show(t);$('t-'+t).focus();
});
document.querySelectorAll('.planbox [data-raum]').forEach(el=>{
 const A=D.raeume[el.getAttribute('data-raum')];
 el.setAttribute('tabindex','0');el.setAttribute('role','button');el.setAttribute('aria-label',A?A.name:'');
 el.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();waehle(el.getAttribute('data-raum'),false)}});
});

try{const s=JSON.parse(sessionStorage.getItem('nordlicht')||'null');if(s&&(!s.r||D.roles[s.r])){Object.assign(st,s)}}catch(x){}
render();
if(location.hash.length>1)use(decodeURIComponent(location.hash.slice(1)),true);  // fragt danach selbst nach
else{show(st.t,true);frage()}
addEventListener('hashchange',()=>use(decodeURIComponent(location.hash.slice(1))));
}
if('serviceWorker' in navigator)addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}));
</script>
</body></html>
'''
