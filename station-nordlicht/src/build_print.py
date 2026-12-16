"""Druck-HTML für drei PDFs (pdf.py macht daraus die PDFs):

  build_karten()   Rollenkarten zum beidseitigen Druck: vorne QR-Code und Code,
                   hinten Name, Beruf und ab wie vielen Personen die Karte mitspielt
                   (Rückseiten gespiegelt, passend zum Wenden an der langen Kante)
  build()          Druck-PDF: Namensschilder, Grundrisse, Ermittlungsbogen, Beobachtungsbogen
  build_notfall()  Notfallmappe für Ausfälle von Handy oder Netz: Lagebericht,
                   alle Rollenblätter im Volltext, Aussagen fehlender Personen,
                   Beobachtungsaufträge, ARGUS-Protokoll und die ARGUS-Update-Zettel
                   für jede Gruppengröße (src/besetzung.py)
"""
from html import escape
import qrcode, qrcode.image.svg
import besetzung
from data import (ARGUS, AUSSAGEN, BEOB_AUFTRAG, BEOB_UPD, BEOB_UPD_ZIEL, BEOB_ZIEL, BEOBACHTER, INTRO, ROLES,
                  RULES, UPD)
BY_N = {r['n']: r for r in ROLES}

def qr(data):
    img = qrcode.make(data, image_factory=qrcode.image.svg.SvgPathImage, box_size=10, border=1,
                      error_correction=qrcode.constants.ERROR_CORRECT_M)
    s = img.to_string(encoding='unicode')
    s = s[s.index('<svg'):]
    return s.replace('<svg ', '<svg class="qr" ', 1)

def num(r):
    return ('N' if r['station'] == 'Nordlicht' else 'K') + f"{r['n']:02d}"

def ab(nr):
    """Ab wie vielen Mitspielenden die Karte Nummer nr gebraucht wird."""
    return max(nr, besetzung.MIN)

# Alle Karten in Ausgabereihenfolge: (Kartennummer, Code, Kopf, Untertitel, Name, Job, Art)
def karten():
    out = []
    for r in ROLES:
        kf = r['station'] != 'Nordlicht'
        out.append((num(r), r['code'], 'Station Nordlicht', 'Rollenkarte · verdeckt ziehen, niemandem zeigen',
                    r['name'], r['job'], 'kf' if kf else '', ab(r['n']),
                    'Außencamp Kap Frost' if kf else 'Station Nordlicht'))
    for b in BEOBACHTER:
        k = besetzung.beob_kurz(b)
        out.append((k, b['code'], 'Ethik-Beobachtung', 'Beobachtungskarte · spielt keine Figur',
                    f'Beobachtung {k}', b['thema'], 'beob', b['n'], 'Ethik-Beobachtung'))
    return out

CSS = """
@page{size:A4;margin:0}
@page plan{size:A4 landscape;margin:0}
*{box-sizing:border-box}
body{margin:0;font-family:Inter,'DejaVu Sans',sans-serif;color:#0b1d2e}
.sheet{width:210mm;height:297mm;page-break-after:always;position:relative;overflow:hidden}
.sheet.plan{page:plan;width:297mm;height:210mm}
.grid4{display:grid;grid-template-columns:105mm 105mm;grid-template-rows:148.5mm 148.5mm}
.grid10{display:grid;grid-template-columns:90mm 90mm;grid-auto-rows:54mm;justify-content:center;align-content:center;height:297mm}
.card{border:0.3mm dashed #9fb6c8;padding:8mm;display:flex;flex-direction:column;align-items:center;text-align:center;position:relative}
.dark{background:#07131f;color:#e8f1f7}
.card .k{font-weight:700;font-size:7mm;letter-spacing:.02em;margin:0}
.card .s{font-size:3.6mm;margin:1mm 0 4mm;opacity:.85}
.qrw{background:#fff;padding:3mm;border-radius:2mm}
.qr{width:52mm;height:52mm;display:block}
.code{font-family:'DejaVu Sans Mono',monospace;font-size:5.2mm;margin-top:4mm;font-weight:700}
.small{font-size:3.2mm;opacity:.8;margin-top:2mm}
.nr{position:absolute;right:5mm;bottom:4mm;font-size:3mm;opacity:.6}
.role{font-size:5.4mm;font-weight:700;margin:0 0 1mm}
.badge{border:0.3mm dashed #9fb6c8;display:grid;grid-template-columns:9mm 1fr;}
.badge .bar{background:#07131f}
.badge.kf .bar{background:#3aa6c9}
.badge.beob .bar{background:#e0a93a}
.card.beob{background:#2b2210}
.card.leer{border:0}
.card.back{border:0;padding:0;background:#fff;color:#0b1d2e;justify-content:flex-start}
.back .band{align-self:stretch;background:#07131f;color:#e8f1f7;font-weight:700;font-size:4.6mm;padding:7mm 8mm 5mm;margin-bottom:9mm}
.back.kf .band{background:#3aa6c9;color:#07131f}
.back.beob .band{background:#e0a93a;color:#2b2210}
.back .bnr{font-family:'DejaVu Sans Mono',monospace;font-weight:700;font-size:6mm;color:#3a5a72}
.back .bname{font-size:8.4mm;font-weight:800;line-height:1.1;margin:3mm 9mm 0}
.back .bjob{font-size:4.4mm;color:#24506f;margin:2mm 9mm 0}
.back .ab{margin-top:auto;margin-bottom:9mm;border:.6mm solid #0b1d2e;border-radius:3mm;padding:3.5mm 9mm 4mm;display:flex;flex-direction:column}
.back .abk{font-size:3.6mm;font-weight:600;color:#3a5a72}
.back .abn{font-size:9mm;font-weight:800;line-height:1.1}
.back .hint{font-size:3mm;color:#3a5a72;margin-bottom:7mm}
.bb{margin:5mm 12mm 0;width:273mm;border-collapse:collapse;font-size:3.4mm}
.bb th,.bb td{border:0.3mm solid #9fb6c8;height:15mm;vertical-align:top;padding:1.5mm 2mm;text-align:left}
.bb th{background:#07131f;color:#e8f1f7;height:8mm;font-weight:600}
.bb .wer{width:38mm}
.bbk{margin:4mm 12mm 0;display:grid;grid-template-columns:1fr 1fr;gap:4mm}
.bbk div{border:0.3mm solid #9fb6c8;border-radius:2mm;height:24mm;padding:2mm 3mm;font-size:3.3mm;font-weight:600;color:#24506f}
.bbkopf{margin:3mm 12mm 0;font-size:3.6mm;display:flex;gap:12mm}
.badge .in{padding:4mm 5mm;display:flex;flex-direction:column;justify-content:center}
.badge .st{font-size:2.9mm;text-transform:none;color:#3a5a72;margin-bottom:1.5mm;font-weight:600}
.badge .nm{font-size:6.4mm;font-weight:800;line-height:1.05}
.badge .jb{font-size:3.9mm;margin-top:1.5mm;color:#24506f}
.ph{padding:10mm 12mm 0}
.ph h1{margin:0;font-size:9mm}
.ph p{margin:1mm 0 0;font-size:3.8mm;color:#3a5a72}
.planimg{position:absolute;left:12mm;right:12mm;top:30mm;bottom:10mm}
.planimg svg{width:100%;height:100%}
.eb{margin:6mm 12mm 0;width:273mm;border-collapse:collapse;font-size:3.4mm}
.eb th,.eb td{border:0.3mm solid #9fb6c8;height:11.5mm;text-align:center}
.eb th{background:#07131f;color:#e8f1f7;height:8mm;font-weight:600}
.eb .nmc{text-align:left;padding-left:2mm;font-weight:600;width:42mm}
.leg{margin:4mm 12mm 0;font-size:3.2mm;color:#24506f}
"""

def font_css(font_dir):
    """Druckschriften als eingebettete @font-face-Regeln, damit das PDF auf jedem
    Rechner gleich aussieht (sonst nimmt Chrome, was installiert ist)."""
    import base64
    from pathlib import Path
    d = Path(font_dir)
    b64 = lambda f: base64.b64encode((d / f).read_bytes()).decode()
    return ("@font-face{font-family:Inter;font-weight:100 900;"
            f"src:url(data:font/woff2;base64,{b64('inter-latin.woff2')}) format('woff2')}}"
            "@font-face{font-family:'DejaVu Sans Mono';font-weight:700;"
            f"src:url(data:font/ttf;base64,{b64('DejaVuSansMono-Bold.ttf')}) format('truetype')}}")


def _vorderseite(k, base_url):
    nr, code, kopf, unter, _nm, _jb, art, ab_n, _st = k
    return (f'<div class="card dark {art if art == "beob" else ""}"><p class="k">{kopf}</p><p class="s">{unter}</p>'
            f'<div class="qrw">{qr(base_url + "#" + code)}</div>'
            f'<div class="code">{code}</div><div class="small">Scannen oder Code auf der Spielseite eintippen</div>'
            f'<div class="nr">{nr} · ab {ab_n} Personen</div></div>')


def _rueckseite(k):
    nr, _code, _kopf, _unter, nm, jb, art, ab_n, st = k
    immer = ab_n == besetzung.MIN
    return (f'<div class="card back {art}"><div class="band">{st}</div><div class="bnr">{nr}</div>'
            f'<div class="bname">{escape(nm)}</div><div class="bjob">{escape(jb)}</div>'
            f'<div class="ab"><span class="abk">{"Spielt immer mit" if immer else "Spielt mit"}</span>'
            f'<span class="abn">ab {ab_n} Personen</span></div>'
            f'<div class="hint">Beim Ziehen liegt diese Seite unten.</div></div>')


def build_karten(base_url, fonts=""):
    """Rollen- und Beobachtungskarten zum beidseitigen Druck. Liefert (html, seiten_info).

    Je vier Karten eine Vorderseite (QR-Code) und gleich danach ihre Rückseite (Name).
    Beim Wenden an der langen Kante tauschen links und rechts: Die Rückseite stellt
    deshalb jede Zeile spiegelverkehrt. seiten_info: (Art, [Kartennummer je Feld, None = leer])."""
    pages, info = [], []
    alle = karten()
    for i in range(0, len(alle), 4):
        bogen = alle[i:i+4] + [None] * (4 - len(alle[i:i+4]))
        vorne = bogen
        hinten = [bogen[1], bogen[0], bogen[3], bogen[2]]
        leer = '<div class="card leer"></div>'
        pages.append('<section class="sheet grid4">'
                     + "".join(_vorderseite(k, base_url) if k else leer for k in vorne) + '</section>')
        info.append(('Rollenkarten Vorderseite', [k[0] if k else None for k in vorne]))
        pages.append('<section class="sheet grid4">'
                     + "".join(_rueckseite(k) if k else leer for k in hinten) + '</section>')
        info.append(('Rollenkarten Rückseite', [k[0] if k else None for k in hinten]))
    html = f'<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><style>{fonts}{CSS}</style></head><body>{"".join(pages)}</body></html>'
    return html, info


def build(plans, fonts=""):
    """Liefert (print_html, seiten_info). fonts: Ergebnis von font_css() oder leer."""
    pages = []
    info = []  # (Art, [Kartennummern]) je Druckseite

    alle = karten()

    # Namensschilder
    for i in range(0, len(alle), 10):
        cells = ''
        for nr, _c, _k, _u, nm, jb, art, _ab, st in alle[i:i+10]:
            cells += f'<div class="badge {art}"><div class="bar"></div><div class="in"><div class="st">{st}</div><div class="nm">{escape(nm)}</div><div class="jb">{escape(jb)}</div></div></div>'
        pages.append(f'<section class="sheet grid10">{cells}</section>')
        info.append(('Namensschilder', [k[0] for k in alle[i:i+10]]))

    PLAN_N = plans['nordlicht']
    PLAN_K = plans['kapfrost']
    pages.append(f'<section class="sheet plan"><div class="ph"><h1>Grundriss Station Nordlicht</h1><p>Antarktis · Erdgeschoss · Stand 14. Juni</p></div><div class="planimg">{PLAN_N}</div></section>')
    info.append(('Grundriss Station Nordlicht', []))
    pages.append(f'<section class="sheet plan"><div class="ph"><h1>Grundriss Außencamp Kap Frost</h1><p>12 km nordöstlich von Nordlicht · Containerlager · Stand 14. Juni</p></div><div class="planimg">{PLAN_K}</div></section>')
    info.append(('Grundriss Außencamp Kap Frost', []))

    times = ['22:20','22:25','22:30','22:35','22:40','22:45','22:50','22:55','23:00','23:05','23:10']
    names = ['Dr. Henrik Vahl'] + [r['name'] for r in ROLES[:10]]
    head = ''.join(f'<th>{t}</th>' for t in times)
    rows = ''.join(f'<tr><td class="nmc">{n}</td>' + '<td></td>'*len(times) + '</tr>' for n in names)
    pages.append(f'''<section class="sheet plan"><div class="ph"><h1>Ermittlungsbogen: Wer war wann wo?</h1>
<p>Tragt ein, wo jede Person war (Kürzel unten). Ein Fragezeichen, wenn es niemand bestätigen kann. Wann wurde der Riegel vorgeschoben, und wer hatte Gelegenheit?</p></div>
<table class="eb"><thead><tr><th>Person</th>{head}</tr></thead><tbody>{rows}</tbody></table>
<p class="leg"><b>Kürzel:</b> Zi = eigenes Zimmer · Me = Messe · Kü = Küche · Fu = Funkraum · Bü = Büro Leitung · Kr = Krankenstation · We = Wetterbüro · Te = Technik · Ge = Generatorraum · La = Labor · BV = Büro Vahl · Ar = Bohrkern-Archiv · LR = Lagerraum · PL = Probenlager · KK = Kühlkammer · HF = hinterer Flur · Dr = draußen · F = Flur</p></section>''')
    info.append(('Ermittlungsbogen (Nordlicht)', []))

    spalten = ['lügt oder verschweigt', 'gibt etwas zu', 'übernimmt Verantwortung', 'schiebt Schuld ab',
               'Beispiel (Uhrzeit, Zitat)']
    rows = ''.join('<tr><td class="wer"></td>' + '<td></td>' * len(spalten) + '</tr>' for _ in range(7))
    pages.append(f'''<section class="sheet plan"><div class="ph"><h1>Beobachtungsbogen: Ethik-Beobachtung</h1>
<p>Für jede Person, die du beobachtest, eine Zeile. Kreuze an oder notiere kurz, was du siehst und hörst. Vor ARGUS und nach ARGUS mit zwei Farben schreiben.</p></div>
<div class="bbkopf"><span><b>Beobachtung:</b> B ____</span><span><b>Thema:</b> ________________________________</span><span><b>Name:</b> ______________________</span></div>
<table class="bb"><thead><tr><th class="wer">Person</th>{''.join(f'<th>{x}</th>' for x in spalten)}</tr></thead><tbody>{rows}</tbody></table>
<div class="bbk"><div>Nach ARGUS: Was hat sich verändert? Wer hat seine Aussage geändert?</div><div>Für die Diskussion: Mein wichtigstes Beispiel für Verantwortung (oder ihr Fehlen)</div></div></section>''')
    info.append(('Beobachtungsbogen (Ethik-Beobachtung)', []))
    html = f'<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><style>{fonts}{CSS}</style></head><body>{"".join(pages)}</body></html>'
    return html, info


# ---------------------------------------------------------------- Notfallmappe

NOTFALL_CSS = """
@page{size:A4;margin:0}
*{box-sizing:border-box}
body{margin:0;font-family:Inter,'DejaVu Sans',sans-serif;color:#0b1d2e;font-size:3.55mm;line-height:1.38}
.sheet{width:210mm;height:297mm;page-break-after:always;position:relative;overflow:hidden}
.nf{padding:13mm 16mm 16mm}
.kopf{display:flex;justify-content:space-between;align-items:center;border-bottom:.6mm solid #0b1d2e;padding-bottom:2mm;margin-bottom:4mm;font-size:3.1mm;color:#3a5a72}
.tag{background:#07131f;color:#e8f1f7;font-weight:700;padding:.8mm 2.6mm;border-radius:1mm}
.tag.kf{background:#3aa6c9;color:#07131f}
.tag.arg{background:#c4501e;color:#fff}
h1{font-size:8.4mm;line-height:1.1;margin:0 0 2mm}
h2{font-size:7.4mm;line-height:1.1;margin:0}
.job{color:#3a5a72;margin:.6mm 0 1mm;font-size:4.1mm}
h3{font-size:3.2mm;text-transform:uppercase;letter-spacing:.05em;color:#24506f;margin:3.4mm 0 1mm}
p{margin:0}
ul,ol{margin:0;padding-left:5mm}
.tl{list-style:none;padding:0}
.tl li{display:grid;grid-template-columns:25mm 1fr;gap:2mm;padding:.7mm 0;border-bottom:.2mm solid #dbe6ee}
.tl b{font-family:'DejaVu Sans Mono',monospace;font-size:3.1mm;padding-top:.3mm}
.geh{background:#fff1e8;border-left:1.2mm solid #c4501e;padding:1.6mm 3mm 2.2mm;margin-top:3.4mm}
.ziel{background:#e3eef5;border-left:1.2mm solid #0b1d2e;padding:1.6mm 3mm 2.2mm;margin-top:3mm}
.geh h3,.ziel h3{margin-top:0}
.fuss{position:absolute;left:16mm;right:16mm;bottom:8mm;font-size:2.8mm;color:#3a5a72;display:flex;justify-content:space-between}
.lead{font-size:4.2mm;margin:2mm 0 4mm}
.box{border:.3mm solid #9fb6c8;border-radius:2mm;padding:3mm 4mm;margin:3mm 0}
.box h3{margin-top:0}
.inh{width:100%;border-collapse:collapse;margin-top:1mm}
.inh td{padding:1.2mm 0;border-bottom:.2mm solid #dbe6ee;vertical-align:top}
.inh td:last-child{text-align:right;white-space:nowrap;padding-left:4mm}
.code{font-family:'DejaVu Sans Mono',monospace;font-weight:700}
.log{width:100%;border-collapse:collapse;margin-top:2mm}
.log td{padding:1.5mm 2mm;border-bottom:.2mm solid #9fb6c8;vertical-align:top}
.log td:first-child{font-family:'DejaVu Sans Mono',monospace;font-weight:700;font-size:3.1mm;white-space:nowrap;width:46mm}
.schluss{margin-top:5mm;border:.5mm solid #0b1d2e;border-radius:2mm;padding:3mm 4mm;font-weight:600}
.zettel{display:grid;grid-template-rows:repeat(3,99mm)}
.z{border-bottom:.3mm dashed #9fb6c8;padding:7mm 16mm 5mm;position:relative;overflow:hidden}
.z:last-child{border-bottom:0}
.z.lang{grid-row:span 2}
.z .kopf{margin-bottom:2.4mm}
.z h2{font-size:5.6mm}
.z .job{font-size:3.4mm;margin:0}
.z h3{margin-top:2.4mm}
.z .txt{white-space:pre-line}
.z .ziel{margin-top:2.4mm}
.tag.beob{background:#e0a93a;color:#2b2210}
.bogen{display:grid;grid-template-rows:repeat(2,148.5mm)}
.b{border-bottom:.3mm dashed #9fb6c8;padding:6mm 16mm 4mm;overflow:hidden}
.b:last-child{border-bottom:0}
.b h2{font-size:6mm}
.b h3{margin-top:2mm}
.b .ziel{margin-top:2.6mm}
.hinw{margin-top:3mm;color:#3a5a72}
.schluss.beob{font-weight:400}
"""


def _p(text):
    return f"<p>{escape(text, quote=False)}</p>"


def _kopf(links, rechts, cls=""):
    return f'<div class="kopf"><span class="tag {cls}">{links}</span><span>{rechts}</span></div>'


def _fuss(rechts):
    return f'<div class="fuss"><span>Station Nordlicht · Notfallmappe</span><span>{rechts}</span></div>'


def _station(r):
    kf = r["station"] != "Nordlicht"
    return ("Außencamp Kap Frost" if kf else "Station Nordlicht"), ("kf" if kf else "")


def _rollenblatt(r):
    st, cls = _station(r)
    abend = "".join(f"<li><b>{escape(t)}</b><span>{escape(x, quote=False)}</span></li>" for t, x in r["abend"])
    return (f'<section class="sheet nf">{_kopf(st, num(r), cls)}'
            f'<h2>{escape(r["name"])}</h2><p class="job">{escape(r["job"])}</p>'
            f'<h3>Das wissen alle über dich</h3>{_p(r["public"])}'
            f'<h3>Du und Vahl</h3>{_p(r["vahl"])}'
            f'<h3>Dein gestriger Abend</h3><ul class="tl">{abend}</ul>'
            f'<h3>Was du gesehen und gehört hast</h3>{_p(r["weiss"])}'
            f'<div class="geh"><h3>Dein Geheimnis</h3>{_p(r["geheimnis"])}</div>'
            f'<div class="ziel"><h3>Dein Ziel</h3>{_p(r["ziel"])}</div>'
            f'{_fuss("Rollenblatt " + num(r) + " · niemandem zeigen")}</section>')


def _zeilen(r, text):
    """Grob geschätzte Zeilen eines Update-Zettels (Text und Ziel)."""
    return sum(max(1, -(-len(z) // 90)) for z in text.split("\n")) + -(-len(UPD[r["n"]]["ziel"]) // 90)


def _lang(r, text):
    """Lange Zettel (z. B. Haller bei 8 oder 9 Personen) bekommen zwei Drittel einer Seite."""
    return _zeilen(r, text) > 10


def _zettel(r, von, bis, text):
    u = UPD[r["n"]]
    return (f'<div class="z{" lang" if _lang(r, text) else ""}">{_kopf("ARGUS-Update · " + besetzung.spanne(von, bis), num(r), "arg")}'
            f'<h2>{escape(r["name"])}</h2><p class="job">{escape(r["job"])}</p>'
            f'<h3>Neu nur für dich</h3><p class="txt">{escape(text, quote=False)}</p>'
            f'<div class="ziel"><h3>Dein neues Ziel</h3>{_p(u["ziel"])}</div></div>')


def _beob(b):
    k = besetzung.beob_kurz(b)
    wer = ", ".join(BY_N[n]["name"] for n in b["personen"])
    fragen = "".join(f"<li>{escape(f, quote=False)}</li>" for f in b["fragen"])
    return (f'<div class="b">{_kopf("Ethik-Beobachtung · ab " + str(b["n"]) + " Personen", k, "beob")}'
            f'<h2>Beobachtung {k}: {escape(b["thema"])}</h2>'
            f'<h3>Dein Auftrag</h3>{_p(BEOB_AUFTRAG + " Du sitzt " + besetzung.beob_platz(b) + ".")}'
            f'<h3>Wen du beobachtest</h3>{_p(wer)}'
            f'<h3>Darauf achtest du</h3><ul>{fragen}</ul>'
            f'<h3>Wenn ARGUS online ist</h3>{_p(BEOB_UPD + " " + BEOB_UPD_ZIEL)}'
            f'<div class="ziel"><h3>Am Ende</h3>{_p(BEOB_ZIEL)}</div></div>')


def build_notfall(fonts=""):
    """Liefert (html, seiten_info) der Notfallmappe."""
    from build_page import ERSATZ_WORT, SCHLUSS, SCHLUSS_BEOB  # build_page braucht dieses Modul nicht: kein Kreisimport
    nord = [r for r in ROLES if r["station"] == "Nordlicht"]
    kap = [r for r in ROLES if r["station"] != "Nordlicht"]
    teile = []  # (Art, Kurztext der Nummern, [(html, [Kartennummern]) je Seite])

    teile.append(("Lagebericht und Spielregeln", "", [(
        f'<section class="sheet nf">{_kopf("Zum Vorlesen oder Austeilen", "Lagebericht")}'
        f'<h1>Lagebericht der Leitstelle</h1><p class="lead">{escape(INTRO, quote=False)}</p>'
        f'<h3>Spielregeln</h3><ul>{"".join(f"<li>{escape(x, quote=False)}</li>" for x in RULES)}</ul>'
        f'<p class="hinw">Bis 10 Personen gibt es kein Kap Frost und keine Funkfenster.</p>'
        f'{_fuss("Lagebericht")}</section>', [])]))
    teile.append(("Rollenblätter Station Nordlicht", "N01–N10", [(_rollenblatt(r), [num(r)]) for r in nord]))
    teile.append(("Rollenblätter Kap Frost", "K11–K17", [(_rollenblatt(r), [num(r)]) for r in kap]))
    aus = "".join(f'<div class="box"><h3>{escape(BY_N[nr]["name"])} · {escape(BY_N[nr]["job"])} '
                  f'(spielt {besetzung.spanne(besetzung.MIN, nr - 1)} nicht mit)</h3>{_p(text)}</div>'
                  for nr, text in sorted(AUSSAGEN.items()))
    teile.append(("Aussagen fehlender Personen", "", [(
        f'<section class="sheet nf">{_kopf("Für alle · nur bei kleinen Gruppen", "Aussagen")}'
        f'<h1>Aussagen</h1><p class="lead">Diese Personen waren in der Nacht auf der Station, spielen heute aber nicht mit. '
        f'Ihre Aussage vorlesen oder für alle auslegen.</p>{aus}{_fuss("Aussagen")}</section>', [])]))
    seiten = []
    for i in range(0, len(BEOBACHTER), 2):
        bb = BEOBACHTER[i:i+2]
        seiten.append((f'<section class="sheet bogen">{"".join(_beob(b) for b in bb)}</section>',
                       [besetzung.beob_kurz(b) for b in bb]))
    teile.append(("Beobachtungsaufträge", "B1–B8", seiten))
    log = "".join(f"<tr><td>{escape(t)}</td><td>{escape(x, quote=False)}</td></tr>" for t, x in ARGUS)
    teile.append(("ARGUS-Protokoll", "", [(
        f'<section class="sheet nf">{_kopf("ARGUS · für alle", "ab Minute 35", "arg")}'
        f'<h1>ARGUS ist wieder online</h1><p class="lead">Protokoll des Stationsservers für die Nacht vom 14. auf den 15. Juni.</p>'
        f'<table class="log">{log}</table><p class="schluss">{escape(SCHLUSS, quote=False)}</p>'
        f'<p class="schluss beob">Ethik-Beobachtung: {escape(SCHLUSS_BEOB, quote=False)}</p>'
        f'{_fuss("ARGUS-Protokoll")}</section>', [])]))
    zettel = [(r, von, bis, text) for r in ROLES for von, bis, text in besetzung.update_varianten(r["n"])]
    gruppen, platz = [], 3  # je Seite drei Plätze; ein langer Zettel braucht zwei
    for x in zettel:
        braucht = 2 if _lang(x[0], x[3]) else 1
        if platz + braucht > 3:
            gruppen.append([])
            platz = 0
        gruppen[-1].append(x)
        platz += braucht
    seiten = [(f'<section class="sheet zettel">{"".join(_zettel(*x) for x in z)}</section>', [num(x[0]) for x in z])
              for z in gruppen]
    teile.append(("Update-Zettel", "N01–K17", seiten))

    # Deckblatt mit Seitenzahlen (Seite 1 ist das Deckblatt)
    inhalt, seite, info = "", 2, [("Deckblatt", [])]
    for art, nr, seiten in teile:
        von, bis = seite, seite + len(seiten) - 1
        inhalt += f"<tr><td>{art}{' ' + nr if nr else ''}</td><td>S. {von if von == bis else f'{von}–{bis}'}</td></tr>"
        info += [(art, nums) for _h, nums in seiten]
        seite = bis + 1
    deck = (f'<section class="sheet nf">{_kopf("Nur für die Lehrkraft", "Station Nordlicht – Tod im Eis")}'
            f'<h1>Notfallmappe</h1><p class="lead">Falls Handys oder Netz ausfallen, läuft das Spiel hiermit auf Papier weiter. '
            f'Am besten einmal drucken und zum Spiel mitnehmen. Sie passt für 8 bis 25 Mitspielende.</p>'
            f'<div class="box"><h3>Ein Handy fällt aus</h3><p>Der Person ihr Rollenblatt geben (Ethik-Beobachtung: ihren Auftrag). '
            f'Wenn ARGUS online geht: das ARGUS-Protokoll zeigen und ihren Update-Zettel geben. Jede Rolle hat einen oder mehrere '
            f'Zettel; oben rechts steht, für welche Gruppengröße er gilt.</p></div>'
            f'<div class="box"><h3>Das Netz fällt aus, die Seiten sind schon offen</h3><p>Den Ersatzcode an die Tafel schreiben: '
            f'<span class="code">{escape(ERSATZ_WORT)}-</span> und die Zahl der Mitspielenden, bei 14 Personen also '
            f'<span class="code">{escape(ERSATZ_WORT)}-14</span>. Alle tippen ihn unter „Code eingeben“ ein, dann zeigt das Handy '
            f'ARGUS auch ohne Netz.</p></div>'
            f'<div class="box"><h3>Alles auf Papier</h3><p>Rollenblätter für die Anzahl verdeckt austeilen: N01–N08 immer, '
            f'dann in Nummernfolge (N09, N10, K11 … K17, ab 18 die Beobachtung B1 … B8). Den Lagebericht vorlesen. '
            f'Bei 8 oder 9 Personen die Aussagen vorlesen. Wenn ARGUS online geht: das ARGUS-Protokoll für jede Kleingruppe '
            f'und für jede Rolle den Update-Zettel, der zur Anzahl passt.</p></div>'
            f'<h3>Inhalt</h3><table class="inh">{inhalt}</table>'
            f'{_fuss("Deckblatt")}</section>')
    pages = [deck] + [h for _a, _n, seiten in teile for h, _nums in seiten]
    assert len(pages) == len(info)
    html = f'<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><style>{fonts}{NOTFALL_CSS}</style></head><body>{"".join(pages)}</body></html>'
    return html, info
