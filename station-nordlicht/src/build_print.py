"""Druck-HTML (Rollenkarten mit QR, Server-Karten, Namensschilder, Grundrisse,
Ermittlungsbogen). pdf.py macht daraus das Druck-PDF."""
import qrcode, qrcode.image.svg
from data import ROLES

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
.srv .k{color:#ff7a3d}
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

    # Server-Karten
    def srv(prefix, roles, label):
        for i in range(0, len(roles), 4):
            cells = ''
            for r in roles[i:i+4]:
                c = prefix + r['code']
                cells += f'''<div class="card srv"><p class="k">ARGUS ist online</p><p class="s">Server-Update · {label}</p>
            <p class="role">{r['name']}</p><p class="s" style="margin-top:0">{r['job']}</p>
            <div class="qrw" style="border:0.4mm solid #0b1d2e">{qr(base_url + '#' + c)}</div>
            <div class="code">{c}</div><div class="nr">{num(r)}</div></div>'''
            pages.append(f'<section class="sheet grid4">{cells}</section>')
            info.append((f'Server-Karten {prefix}… ({label})', [num(r) for r in roles[i:i+4]]))

    srv('aurora-', ROLES, 'Spiel mit Kap Frost')
    srv('argus-', ROLES[:10], 'Spiel nur Nordlicht (10er)')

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
