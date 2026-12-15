"""Druck-HTML für zwei PDFs (pdf.py macht daraus die PDFs):

  build()          Druck-PDF: Rollenkarten mit QR, Namensschilder, Grundrisse,
                   Ermittlungsbogen
  build_notfall()  Notfallmappe für Ausfälle von Handy oder Netz: Lagebericht,
                   alle Rollenblätter im Volltext, ARGUS-Protokoll und die
                   ARGUS-Update-Zettel beider Varianten
"""
from html import escape
import qrcode, qrcode.image.svg
from data import ARGUS, INTRO, ROLES, RULES, UPD

def qr(data):
    img = qrcode.make(data, image_factory=qrcode.image.svg.SvgPathImage, box_size=10, border=1,
                      error_correction=qrcode.constants.ERROR_CORRECT_M)
    s = img.to_string(encoding='unicode')
    s = s[s.index('<svg'):]
    return s.replace('<svg ', '<svg class="qr" ', 1)

def num(r):
    return ('N' if r['station'] == 'Nordlicht' else 'K') + f"{r['n']:02d}"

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


def build(base_url, plans, fonts=""):
    """Liefert (print_html, seiten_info). fonts: Ergebnis von font_css() oder leer."""
    pages = []
    info = []  # (Art, [Kartennummern]) je Druckseite

    # Rollenkarten
    for i in range(0, 17, 4):
        cells = ''
        for r in ROLES[i:i+4]:
            cells += f'''<div class="card dark"><p class="k">Station Nordlicht</p><p class="s">Rollenkarte · verdeckt ziehen, niemandem zeigen</p>
        <div class="qrw">{qr(base_url + '#' + r['code'])}</div>
        <div class="code">{r['code']}</div><div class="small">Scannen oder Code auf der Spielseite eintippen</div><div class="nr">{num(r)}</div></div>'''
        pages.append(f'<section class="sheet grid4">{cells}</section>')
        info.append(('Rollenkarten', [num(r) for r in ROLES[i:i+4]]))

    # Namensschilder
    for i in range(0, 17, 10):
        cells = ''
        for r in ROLES[i:i+10]:
            kf = r['station'] != 'Nordlicht'
            st = 'Außencamp Kap Frost' if kf else 'Station Nordlicht'
            cells += f'<div class="badge {"kf" if kf else ""}"><div class="bar"></div><div class="in"><div class="st">{st}</div><div class="nm">{r["name"]}</div><div class="jb">{r["job"]}</div></div></div>'
        pages.append(f'<section class="sheet grid10">{cells}</section>')
        info.append(('Namensschilder', [num(r) for r in ROLES[i:i+10]]))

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
.z .kopf{margin-bottom:2.4mm}
.z h2{font-size:5.6mm}
.z .job{font-size:3.4mm;margin:0}
.z h3{margin-top:2.4mm}
.z .txt{white-space:pre-line}
.z .ziel{margin-top:2.4mm}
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


def _zettel(r, variante):
    u = UPD[r["n"]]
    text = u["u"] if variante == "u" else u.get("v", u["u"])
    titel = "mit Kap Frost" if variante == "u" else "nur Nordlicht (10 Personen)"
    return (f'<div class="z">{_kopf("ARGUS-Update · " + titel, num(r), "arg")}'
            f'<h2>{escape(r["name"])}</h2><p class="job">{escape(r["job"])}</p>'
            f'<h3>Neu nur für dich</h3><p class="txt">{escape(text, quote=False)}</p>'
            f'<div class="ziel"><h3>Dein neues Ziel</h3>{_p(u["ziel"])}</div></div>')


def build_notfall(fonts=""):
    """Liefert (html, seiten_info) der Notfallmappe."""
    from build_page import ERSATZ, SCHLUSS  # build_page braucht dieses Modul nicht: kein Kreisimport
    ersatz = {v: c for c, v in ERSATZ.items()}
    nord = [r for r in ROLES if r["station"] == "Nordlicht"]
    kap = [r for r in ROLES if r["station"] != "Nordlicht"]
    teile = []  # (Art, [Kartennummern], [html je Seite])

    teile.append(("Lagebericht und Spielregeln", [], [
        f'<section class="sheet nf">{_kopf("Zum Vorlesen oder Austeilen", "Lagebericht")}'
        f'<h1>Lagebericht der Leitstelle</h1><p class="lead">{escape(INTRO, quote=False)}</p>'
        f'<h3>Spielregeln</h3><ul>{"".join(f"<li>{escape(x, quote=False)}</li>" for x in RULES)}</ul>'
        f'{_fuss("Lagebericht")}</section>']))
    teile.append(("Rollenblätter Station Nordlicht", [num(r) for r in nord], [_rollenblatt(r) for r in nord]))
    teile.append(("Rollenblätter Kap Frost", [num(r) for r in kap], [_rollenblatt(r) for r in kap]))
    log = "".join(f"<tr><td>{escape(t)}</td><td>{escape(x, quote=False)}</td></tr>" for t, x in ARGUS)
    teile.append(("ARGUS-Protokoll", [], [
        f'<section class="sheet nf">{_kopf("ARGUS · für alle", "ab Minute 35", "arg")}'
        f'<h1>ARGUS ist wieder online</h1><p class="lead">Protokoll des Stationsservers für die Nacht vom 14. auf den 15. Juni.</p>'
        f'<table class="log">{log}</table><p class="schluss">{escape(SCHLUSS, quote=False)}</p>'
        f'{_fuss("ARGUS-Protokoll")}</section>']))
    for variante, rollen, art in (("u", ROLES, "Update-Zettel mit Kap Frost"),
                                  ("v", nord, "Update-Zettel nur Nordlicht")):
        seiten = []
        for i in range(0, len(rollen), 3):
            seiten.append(f'<section class="sheet zettel">{"".join(_zettel(r, variante) for r in rollen[i:i+3])}</section>')
        teile.append((art, [num(r) for r in rollen], seiten))

    # Deckblatt mit Seitenzahlen (Seite 1 ist das Deckblatt)
    inhalt, seite, info = "", 2, [("Deckblatt", [])]
    for art, nums, seiten in teile:
        von, bis = seite, seite + len(seiten) - 1
        nr = f"{nums[0]}–{nums[-1]}" if nums else ""
        inhalt += f"<tr><td>{art}{' ' + nr if nr else ''}</td><td>S. {von if von == bis else f'{von}–{bis}'}</td></tr>"
        for k, h in enumerate(seiten):
            info.append((art, nums[k*3:k*3+3] if art.startswith("Update") else nums[k:k+1] if art.startswith("Rollen") else []))
        seite = bis + 1
    deck = (f'<section class="sheet nf">{_kopf("Nur für die Lehrkraft", "Station Nordlicht – Tod im Eis")}'
            f'<h1>Notfallmappe</h1><p class="lead">Falls Handys oder Netz ausfallen, läuft das Spiel hiermit auf Papier weiter. '
            f'Am besten einmal drucken und zum Spiel mitnehmen.</p>'
            f'<div class="box"><h3>Ein Handy fällt aus</h3><p>Der Person ihr Rollenblatt geben. Wenn ARGUS online geht: '
            f'das ARGUS-Protokoll zeigen und ihren Update-Zettel der richtigen Variante geben.</p></div>'
            f'<div class="box"><h3>Das Netz fällt aus, die Seiten sind schon offen</h3><p>Den Ersatzcode an die Tafel schreiben. '
            f'Alle tippen ihn unter „Code eingeben“ ein, dann zeigt das Handy ARGUS auch ohne Netz:</p>'
            f'<ul><li>mit Kap Frost (11–17 Personen): <span class="code">{escape(ersatz["u"])}</span></li>'
            f'<li>nur Nordlicht (10 Personen): <span class="code">{escape(ersatz["v"])}</span></li></ul></div>'
            f'<div class="box"><h3>Alles auf Papier</h3><p>Rollenblätter verdeckt austeilen und den Lagebericht vorlesen. '
            f'Wenn ARGUS online geht: das ARGUS-Protokoll für jede Kleingruppe und die Update-Zettel der richtigen Variante. '
            f'Mit Kap Frost bekommen alle den Zettel „mit Kap Frost“, auch Nordlicht.</p></div>'
            f'<h3>Inhalt</h3><table class="inh">{inhalt}</table>'
            f'{_fuss("Deckblatt")}</section>')
    pages = [deck] + [h for _a, _n, seiten in teile for h in seiten]
    assert len(pages) == len(info)
    html = f'<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><style>{fonts}{NOTFALL_CSS}</style></head><body>{"".join(pages)}</body></html>'
    return html, info
