"""Grundrisse als SVG: Station Nordlicht und Außencamp Kap Frost.

Jeder Raum, Flur und Außenbereich trägt data-raum="<id>" (ids wie in orte.py).
Damit macht die Spielseite die Pläne anklickbar; im Druck ändert das nichts.
"""
INK = '#0b1d2e'
def grp(rid, inner):
    """Fasst die Zeichnung eines Raums unter seiner id zusammen."""
    return f'<g data-raum="{rid}">{inner}</g>'
def hit(rid, x, y, w, h):
    """Unsichtbare Klickfläche (z. B. für eine Hälfte des Hauptflurs)."""
    return f'<rect data-raum="{rid}" x="{x}" y="{y}" width="{w}" height="{h}" fill="#ffffff" fill-opacity="0"/>'
def room(x, y, w, h, label, sub='', fill='#f4f8fb', fs=13, rid=None):
    t = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{INK}" stroke-width="2.5"/>'
    cy = y + h/2 + (0 if not sub else -6)
    t += f'<text x="{x+w/2}" y="{cy+4}" text-anchor="middle" font-size="{fs}" font-weight="700">{label}</text>'
    if sub:
        t += f'<text x="{x+w/2}" y="{cy+18}" text-anchor="middle" font-size="10.5" fill="#3a5a72">{sub}</text>'
    return grp(rid, t) if rid else t
def door(x, y, horiz=True, w=16):
    return (f'<line x1="{x}" y1="{y}" x2="{x+w}" y2="{y}" stroke="#f4f8fb" stroke-width="5"/>' if horiz
            else f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y+w}" stroke="#f4f8fb" stroke-width="5"/>')
def svg(body, vb='0 0 1000 560'):
    return (f'<svg viewBox="{vb}" xmlns="http://www.w3.org/2000/svg" font-family="Inter, DejaVu Sans, sans-serif" fill="{INK}">'
            f'<rect width="1000" height="560" fill="#ffffff"/>{body}</svg>')
def north(x, y):
    return f'<g transform="translate({x} {y})"><path d="M0 -22 L9 10 L0 4 L-9 10Z" fill="{INK}"/><text y="26" text-anchor="middle" font-size="13" font-weight="700">N</text></g>'

# ---------- Nordlicht ----------
b = ''
# Schnee/Gelände
b += '<rect x="0" y="0" width="1000" height="560" fill="#eef5f9"/>'
b += hit('draussen', 560, 30, 380, 80)
# Messrunde-Pfad
b += '<path d="M600 105 C700 70 860 70 930 95 C950 100 935 108 935 112" fill="none" stroke="#3aa6c9" stroke-width="2.5" stroke-dasharray="7 6"/>'
b += '<text x="760" y="64" text-anchor="middle" font-size="12" fill="#24506f">Messrunde Meteorologie (draußen)</text>'
# Wetterstation
b += '<g transform="translate(600 98)"><line x1="0" y1="0" x2="0" y2="-34" stroke="#24506f" stroke-width="3"/><circle cy="-36" r="5" fill="#3aa6c9"/></g><text x="612" y="78" font-size="11" fill="#24506f">Wetterstation</text>'
# Generator separat
b += grp('generator', room(40, 190, 90, 150, 'Generator-', 'raum', fill='#e6e9ec')
         + '<text x="85" y="290" text-anchor="middle" font-size="10.5" fill="#3a5a72">(Gen. 1 + 2)</text>')
b += grp('treibstoff', '<rect x="50" y="360" width="70" height="40" rx="18" fill="#dfe4e8" stroke="#0b1d2e" stroke-width="2"/><text x="85" y="384" text-anchor="middle" font-size="10.5">Treibstoff</text>')
b += f'<rect x="130" y="252" width="20" height="36" fill="#f4f8fb" stroke="{INK}" stroke-width="2.5"/>'
# Hauptflur
b += f'<rect x="150" y="250" width="790" height="40" fill="#ffffff" stroke="{INK}" stroke-width="2.5"/>'
b += hit('flur-wohn', 150, 250, 502, 40) + hit('flur-labor', 652, 250, 288, 40)
b += '<text x="300" y="275" text-anchor="middle" font-size="12" fill="#3a5a72">Hauptflur Wohntrakt</text>'
b += '<text x="800" y="275" text-anchor="middle" font-size="12" fill="#3a5a72">Hauptflur Labortrakt</text>'
# Wohntrakt oben/unten
top = ['Okafor', 'Larsen', 'Ruiz', 'Brandt', 'Sommer']
bot = ['Wielicki', 'Lindqvist', 'Haller', 'Dahl', 'Torres']
for i, n in enumerate(top):
    x = 150 + i*56
    b += room(x, 130, 56, 120, n, 'Zimmer', fs=11.5, rid=f'zimmer-{n.lower()}')
    b += door(x+20, 250)
for i, n in enumerate(bot):
    x = 150 + i*56
    b += room(x, 290, 56, 120, n, 'Gast' if n=='Dahl' else 'Zimmer', fs=11, rid=f'zimmer-{n.lower()}')
    b += door(x+20, 290)
# Zentrum oben
cen = [('Funk-', 'raum', 'funkraum'), ('Büro', 'Leitung', 'buero-leitung'),
       ('Kranken-', 'station', 'krankenstation'), ('Wetter-', 'büro', 'wetterbuero')]
for i, (n, s, rid) in enumerate(cen):
    x = 430 + i*55
    b += room(x, 130, 55, 120, n, s, fs=11.5, rid=rid)
    b += door(x+19, 250)
# Zentrum unten
b += room(430, 290, 130, 140, 'Messe', 'Essen · Aufenthalt', rid='messe')
b += door(470, 290, w=30)
b += '<text x="485" y="305" text-anchor="middle" font-size="9" fill="#3a5a72">Tür</text>'
b += room(560, 290, 50, 140, 'Küche', fs=12, rid='kueche')
b += door(577, 290)
b += room(610, 290, 40, 140, 'Tech-', 'nik', fill='#e6e9ec', fs=11, rid='technik')
b += door(622, 290)
b += '<text x="630" y="448" text-anchor="middle" font-size="10" fill="#3a5a72">Stromverteilung</text>'
# Labortrakt oben
b += room(650, 130, 110, 120, 'Labor', 'Projekt KRYO', fill='#e3eef5', rid='labor')
b += door(690, 250)
b += room(760, 130, 60, 120, 'Büro', 'Dr. Vahl', fill='#e3eef5', fs=12, rid='buero-vahl')
b += door(782, 250)
b += f'<line x1="772" y1="130" x2="808" y2="130" stroke="#3aa6c9" stroke-width="6"/><text x="790" y="122" text-anchor="middle" font-size="10" fill="#24506f">Fenster</text>'
b += room(820, 130, 45, 120, 'Proben-', 'lager', fill='#e3eef5', fs=10.5, rid='probenlager')
b += door(834, 250)
b += room(865, 130, 75, 120, 'Kühl-', 'kammer', fill='#cde6f2', fs=12, rid='kuehlkammer')
b += door(890, 250, w=22)
b += '<text x="902" y="160" text-anchor="middle" font-size="10.5" fill="#24506f">−24 °C</text>'
b += f'<rect x="887" y="232" width="28" height="7" fill="#ff7a3d" stroke="{INK}" stroke-width="1.2"/>'
b += '<text x="902" y="224" text-anchor="middle" font-size="9" fill="#b3471b">Notknopf</text>'
b += '<rect x="890" y="253" width="22" height="5" fill="#b3471b"/><text x="901" y="276" text-anchor="middle" font-size="9.5" fill="#b3471b">Außenriegel</text>'
# Labortrakt unten
b += room(650, 290, 140, 120, 'Bohrkern-', 'Archiv', fill='#e3eef5', rid='archiv')
b += door(690, 290)
b += room(790, 290, 150, 120, 'Lagerraum', 'Vorräte', rid='lagerraum')
b += door(888, 290)
# hinterer Flur
b += grp('flur-hinten',
         f'<rect x="940" y="110" width="36" height="180" fill="#ffffff" stroke="{INK}" stroke-width="2.5"/>'
         f'<line x1="940" y1="252" x2="940" y2="288" stroke="#ffffff" stroke-width="5"/>'
         '<text x="958" y="200" text-anchor="middle" font-size="11" fill="#3a5a72" transform="rotate(-90 958 200)">hinterer Flur</text>'
         f'<rect x="944" y="98" width="28" height="12" fill="#ffffff" stroke="{INK}" stroke-width="2"/><text x="958" y="92" text-anchor="middle" font-size="10">Notausgang</text>')
# Labortrakt-Tür
b += '<line x1="652" y1="252" x2="652" y2="288" stroke="#b3471b" stroke-width="4" stroke-dasharray="5 3"/>'
b += '<text x="657" y="303" font-size="9.5" fill="#b3471b">← Labortrakt-Tür (Badge-Leser, Kreis C)</text>'
# Kamera im Flur
b += '<g transform="translate(600 286)"><rect x="-8" y="-6" width="16" height="12" rx="2" fill="#24506f"/><path d="M8 -3 L16 -7 L16 7 L8 3Z" fill="#24506f"/></g>'
b += '<text x="600" y="246" text-anchor="middle" font-size="10" fill="#24506f">Flurkamera</text>'
# Außenkamera
b += f'<g transform="translate(988 100)"><rect x="-8" y="0" width="16" height="12" rx="2" fill="#24506f"/><path d="M-8 3 L-15 -1 L-15 13 L-8 9Z" fill="#24506f"/></g><text x="996" y="72" text-anchor="end" font-size="10" fill="#24506f">Außenkamera</text>'
# Funkmast
b += '<g transform="translate(457 110)"><line y1="20" y2="-30" stroke="#24506f" stroke-width="3"/><circle cy="-32" r="4" fill="#ff7a3d"/></g><text x="470" y="84" font-size="10" fill="#24506f">Funkmast</text>'
# Eingang
b += f'<rect x="480" y="430" width="30" height="20" fill="#ffffff" stroke="{INK}" stroke-width="2"/><text x="495" y="466" text-anchor="middle" font-size="11">Haupteingang</text>'
# Legende / Maßstab
b += north(60, 70)
b += '<g transform="translate(40 500)"><line x1="0" y1="0" x2="100" y2="0" stroke="#0b1d2e" stroke-width="3"/><line x1="0" y1="-5" x2="0" y2="5" stroke="#0b1d2e" stroke-width="2"/><line x1="100" y1="-5" x2="100" y2="5" stroke="#0b1d2e" stroke-width="2"/><text x="50" y="20" text-anchor="middle" font-size="11">ca. 10 m</text></g>'
b += '<text x="960" y="530" text-anchor="end" font-size="11" fill="#3a5a72">Labortrakt hellblau · Technik grau · Messrunde gestrichelt</text>'
PLAN_NORDLICHT = svg(b)

# ---------- Kap Frost ----------
k = '<rect x="0" y="0" width="1000" height="560" fill="#eef5f9"/>'
k += grp('kf-hof',
         '<rect x="250" y="170" width="440" height="220" rx="10" fill="#ffffff" stroke="#9fb6c8" stroke-width="2" stroke-dasharray="6 6"/>'
         '<text x="470" y="285" text-anchor="middle" font-size="14" fill="#3a5a72">Hof (Schnee)</text>'
         '<text x="470" y="303" text-anchor="middle" font-size="11" fill="#3a5a72">Sturmleinen zwischen allen Containern</text>')
def cont(x, y, w, h, label, sub='', fill='#f4f8fb', rid=None):
    return room(x, y, w, h, label, sub, fill=fill, fs=13, rid=rid)
k += cont(250, 80, 150, 80, 'Funkcontainer', 'Funk · Kamera-Monitor', fill='#e3eef5', rid='kf-funk')
k += '<text x="325" y="175" text-anchor="middle" font-size="10" fill="#3a5a72">Monitor zeigt Außenkamera Nordlicht</text>'
k += cont(410, 80, 130, 80, 'Laborcontainer', 'Bohrkerne · Auswertung', fill='#e3eef5', rid='kf-labor')
k += cont(550, 80, 140, 80, 'Messe + Küche', rid='kf-messe')
k += cont(150, 180, 90, 100, 'Wohn-', 'container 1', rid='kf-wohn1')
k += '<text x="195" y="298" text-anchor="middle" font-size="10" fill="#3a5a72">Achterberg, Baumann,</text><text x="195" y="311" text-anchor="middle" font-size="10" fill="#3a5a72">Demir</text>'
k += cont(150, 320, 90, 100, 'Wohn-', 'container 2', rid='kf-wohn2')
k += '<text x="195" y="438" text-anchor="middle" font-size="10" fill="#3a5a72">Kowalski, Roth,</text><text x="195" y="451" text-anchor="middle" font-size="10" fill="#3a5a72">Sörensen, Mbeki</text>'
k += cont(700, 180, 110, 90, 'Werkstatt', 'Technik · Ersatzteile', fill='#e6e9ec', rid='kf-werkstatt')
k += cont(700, 280, 110, 90, 'Sanitäts-', 'container', rid='kf-sani')
k += cont(250, 400, 200, 80, 'Lager', 'Vorräte · Logistik', rid='kf-lager')
k += grp('kf-treibstoff', f'<rect x="470" y="410" width="90" height="60" rx="26" fill="#dfe4e8" stroke="{INK}" stroke-width="2.5"/><text x="515" y="445" text-anchor="middle" font-size="12" font-weight="700">Treibstoff</text>')
k += grp('kf-bohrzelt', f'<path d="M600 400 L690 400 L720 480 L570 480Z" fill="#f4f8fb" stroke="{INK}" stroke-width="2.5"/><text x="645" y="448" text-anchor="middle" font-size="13" font-weight="700">Bohrzelt</text><text x="645" y="464" text-anchor="middle" font-size="10.5" fill="#3a5a72">Eiskernbohrung</text>')
k += '<g transform="translate(330 60)"><line y1="20" y2="-30" stroke="#24506f" stroke-width="3"/><circle cy="-32" r="4" fill="#ff7a3d"/></g><text x="343" y="34" font-size="10.5" fill="#24506f">Funkantenne</text>'
k += f'<g transform="translate(880 300)"><path d="M0 0 L70 0" stroke="{INK}" stroke-width="3"/><path d="M70 -9 L88 0 L70 9Z" fill="{INK}"/></g>'
k += '<text x="910" y="282" text-anchor="middle" font-size="13" font-weight="700">Station Nordlicht</text><text x="910" y="330" text-anchor="middle" font-size="11" fill="#3a5a72">12 km · im Sturm</text><text x="910" y="345" text-anchor="middle" font-size="11" fill="#3a5a72">nicht erreichbar</text>'
k += north(60, 70)
k += '<text x="960" y="530" text-anchor="end" font-size="11" fill="#3a5a72">Kontakt zu Nordlicht nur über Funk: alle 5 Minuten für 1 Minute</text>'
PLAN_KAPFROST = svg(k)


def build():
    """Liefert die beiden Grundrisse als SVG-Text."""
    return {"nordlicht": PLAN_NORDLICHT, "kapfrost": PLAN_KAPFROST}
