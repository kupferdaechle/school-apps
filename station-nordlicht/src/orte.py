"""Räume der beiden Pläne und wo die Zeiteinträge der Rollen spielen.

RAEUME     id → Station, Name, Angaben aus dem Plan, Bewohner (Rollennummern).
           Die ids stehen als data-raum="…" in den Plan-SVGs (build_plans.py).
           "info" enthält nur, was auch auf dem gedruckten Plan steht.
ABEND_ORTE Rollennummer → eine Liste pro Eintrag in "abend" (data.py), gleiche
           Reihenfolge: die Räume, in denen dieser Eintrag spielt, oder None,
           wenn der Text keinen Ort nennt und die Lehrkraft keinen festgelegt hat.
ARGUS_ORTE Eintrag im ARGUS-Protokoll (Index wie in data.ARGUS) → Räume.

Zuordnungsregeln, wo der Text den Raum nicht wörtlich nennt:
  - Abendessen 19:00 → Messe.
  - "ins Bett" → eigenes Zimmer (Kap Frost: Wohncontainer laut Plan).
  - Begegnungen oder Beobachtungen unterwegs → der Flurabschnitt, auf dem
    sie passieren; Grenze zwischen den Abschnitten ist die Labortrakt-Tür.
  - Ein Zeitpunkt innerhalb eines vorher genannten Zeitraums → dessen Raum.
  - Außenriegel und Notknopf → Kühlkammer.
"""

NORDLICHT, KAPFROST = "Nordlicht", "Kap Frost"


def _raum(station, name, info=(), bewohner=(), trakt=None):
    return {"station": station, "name": name, "info": list(info),
            "bewohner": list(bewohner), "trakt": trakt}


W, L = "Wohntrakt", "Labortrakt"
RAEUME = {
    # Station Nordlicht
    "draussen": _raum(NORDLICHT, "Draußen", ["Messrunde Meteorologie", "Wetterstation", "Außenkamera am Notausgang"]),
    "generator": _raum(NORDLICHT, "Generatorraum", ["Generator 1 + 2"]),
    "treibstoff": _raum(NORDLICHT, "Treibstoff"),
    "flur-wohn": _raum(NORDLICHT, "Hauptflur Wohntrakt", ["Flurkamera"], trakt=W),
    "flur-labor": _raum(NORDLICHT, "Hauptflur Labortrakt", ["Labortrakt-Tür (Badge-Leser, Kreis C)"], trakt=L),
    "zimmer-okafor": _raum(NORDLICHT, "Zimmer Okafor", bewohner=[1], trakt=W),
    "zimmer-larsen": _raum(NORDLICHT, "Zimmer Larsen", bewohner=[2], trakt=W),
    "zimmer-ruiz": _raum(NORDLICHT, "Zimmer Ruiz", bewohner=[3], trakt=W),
    "zimmer-brandt": _raum(NORDLICHT, "Zimmer Brandt", bewohner=[4], trakt=W),
    "zimmer-sommer": _raum(NORDLICHT, "Zimmer Sommer", bewohner=[5], trakt=W),
    "zimmer-wielicki": _raum(NORDLICHT, "Zimmer Wielicki", bewohner=[6], trakt=W),
    "zimmer-lindqvist": _raum(NORDLICHT, "Zimmer Lindqvist", bewohner=[7], trakt=W),
    "zimmer-haller": _raum(NORDLICHT, "Zimmer Haller", bewohner=[8], trakt=W),
    "zimmer-dahl": _raum(NORDLICHT, "Zimmer Dahl", ["Gast"], bewohner=[9], trakt=W),
    "zimmer-torres": _raum(NORDLICHT, "Zimmer Torres", bewohner=[10], trakt=W),
    "funkraum": _raum(NORDLICHT, "Funkraum", ["Funkmast"], trakt=W),
    "buero-leitung": _raum(NORDLICHT, "Büro Leitung", trakt=W),
    "krankenstation": _raum(NORDLICHT, "Krankenstation", trakt=W),
    "wetterbuero": _raum(NORDLICHT, "Wetterbüro", trakt=W),
    "messe": _raum(NORDLICHT, "Messe", ["Essen · Aufenthalt", "Haupteingang"], trakt=W),
    "kueche": _raum(NORDLICHT, "Küche", trakt=W),
    "technik": _raum(NORDLICHT, "Technik", ["Stromverteilung"], trakt=W),
    "labor": _raum(NORDLICHT, "Labor", ["Projekt KRYO"], trakt=L),
    "buero-vahl": _raum(NORDLICHT, "Büro Dr. Vahl", ["Fenster"], trakt=L),
    "probenlager": _raum(NORDLICHT, "Probenlager", trakt=L),
    "kuehlkammer": _raum(NORDLICHT, "Kühlkammer", ["−24 °C", "Notknopf innen", "Außenriegel an der Tür"], trakt=L),
    "archiv": _raum(NORDLICHT, "Bohrkern-Archiv", trakt=L),
    "lagerraum": _raum(NORDLICHT, "Lagerraum", ["Vorräte"], trakt=L),
    "flur-hinten": _raum(NORDLICHT, "Hinterer Flur", ["Notausgang"], trakt=L),
    # Außencamp Kap Frost
    "kf-hof": _raum(KAPFROST, "Hof", ["Schnee", "Sturmleinen zwischen allen Containern"]),
    "kf-funk": _raum(KAPFROST, "Funkcontainer", ["Funk · Kamera-Monitor", "Monitor zeigt Außenkamera Nordlicht", "Funkantenne"]),
    "kf-labor": _raum(KAPFROST, "Laborcontainer", ["Bohrkerne · Auswertung"]),
    "kf-messe": _raum(KAPFROST, "Messe + Küche"),
    "kf-wohn1": _raum(KAPFROST, "Wohncontainer 1", bewohner=[11, 12, 13]),
    "kf-wohn2": _raum(KAPFROST, "Wohncontainer 2", bewohner=[14, 15, 16, 17]),
    "kf-werkstatt": _raum(KAPFROST, "Werkstatt", ["Technik · Ersatzteile"]),
    "kf-sani": _raum(KAPFROST, "Sanitätscontainer"),
    "kf-lager": _raum(KAPFROST, "Lager", ["Vorräte · Logistik"]),
    "kf-treibstoff": _raum(KAPFROST, "Treibstoff"),
    "kf-bohrzelt": _raum(KAPFROST, "Bohrzelt", ["Eiskernbohrung"]),
}

ABEND_ORTE = {
    1: [  # Okafor
        ["messe"],                         # 19:00 Abendessen
        ["buero-leitung"],                # 20:35 Treibstoffbericht lesen (von der Lehrkraft bestätigt)
        ["buero-leitung"],                # 20:41–20:46 Mail an Larsen (von der Lehrkraft bestätigt)
        ["buero-vahl"],                    # 22:15–22:22
        ["buero-leitung"],                 # 22:22–22:42 "dein Büro"
        ["kueche"],                        # 22:42–22:48
        ["buero-leitung", "zimmer-okafor"],  # 22:48 Büro, 23:30 Bett
    ],
    2: [  # Larsen
        ["messe"],                         # 19:00
        None,                              # 20:41–20:46 Mail von Okafor
        ["technik"],                       # 21:31 Stromkreis C
        ["generator"],                     # 21:35–22:33
        ["flur-wohn", "flur-labor"],       # 22:33 nach Osten: Dahl, Torres, Brandt an der Tür
        ["lagerraum"],                     # 22:36–22:50
        ["flur-labor", "flur-wohn"],       # 22:50 zurück, Licht unter Vahls Tür
        ["generator"],                     # 22:53–00:30
    ],
    3: [  # Ruiz
        ["messe"],                         # 19:00
        ["zimmer-ruiz"],                   # 20:00–22:38
        ["zimmer-ruiz"],                   # 22:38 Nachricht (Ende des Zeitraums davor)
        ["flur-wohn"],                     # 22:39 Dahl kommt entgegen
        ["flur-labor"],                    # 22:40 sieht Vahl
        ["kuehlkammer"],                   # 22:41 Außenriegel
        ["buero-vahl"],                    # 22:43–23:02
        ["flur-labor", "flur-wohn"],       # 23:03 zurück, Wielicki an der Küche
        ["zimmer-ruiz"],                   # 23:15 Nachricht, dann Bett
    ],
    4: [  # Brandt
        ["messe"],                         # 19:00
        ["funkraum"],                      # 21:50–22:25
        ["flur-wohn"],                     # 22:27 vor der Krankenstation
        ["labor"],                         # 22:28–22:35
        ["flur-labor", "flur-wohn"],       # 22:35 Larsen an der Tür, Torres vor Technik
        ["messe"],                         # 22:36
        ["kueche"],                        # 22:45–22:49
        ["messe"],                         # 22:49–23:45
    ],
    5: [  # Sommer
        ["messe"],                         # 19:00
        ["krankenstation"],                # 21:00–22:52
        ["krankenstation"],                # 22:24 Vahl holt Tabletten (während der Inventur)
        ["flur-labor", "probenlager"],     # 22:52–22:55
        ["krankenstation", "zimmer-sommer"],  # 22:55, 23:15 Bett
    ],
    6: [  # Wielicki
        ["messe"],                         # 19:00 Streit beim Abendessen
        ["kueche"],                        # 20:00–22:30
        ["zimmer-wielicki"],               # 22:30–23:02
        ["flur-wohn"],                     # 23:03 Ruiz an der Küche
        ["flur-hinten"],                   # 23:06 Zigarette, Klopfen
        ["zimmer-wielicki"],               # 23:10
        ["kuehlkammer"],                   # 07:10
    ],
    7: [  # Lindqvist
        ["messe"],                         # 19:00
        ["wetterbuero"],                   # 20:00–22:43
        ["flur-labor", "flur-hinten"],     # 22:43–22:45 durch den Labortrakt zum Notausgang
        ["draussen"],                      # 22:45–22:55
        ["flur-hinten", "wetterbuero"],    # 22:56
        ["messe"],                         # 23:00–23:45
    ],
    8: [  # Haller
        ["messe"],                         # 19:00
        None,                              # 21:15 Satellitentelefonat mitgehört
        ["funkraum"],                      # 21:50–22:25
        ["messe"],                         # 22:30
        ["messe"],                         # 22:34 durch die offene Tür
        ["messe"],                         # 22:36
        ["funkraum", "flur-wohn"],         # 22:50–22:52 Larsen auf dem Flur
        ["messe"],                         # 23:00–23:45
    ],
    9: [  # Dahl
        ["messe"],                         # 19:00
        ["messe"],                         # 20:00–22:38
        ["messe"],                         # 22:34 (während des Zeitraums davor)
        ["flur-wohn", "zimmer-dahl"],      # 22:38 Ruiz kommt entgegen
        ["zimmer-dahl"],                   # 22:40
    ],
    10: [  # Torres
        ["buero-vahl"],                    # 19:45
        None,                              # 21:31 Flurkamera geht aus
        ["flur-wohn"],                     # 22:33–22:37 am Technikraum
        ["zimmer-torres"],                 # 22:37–24:00
        ["kuehlkammer", "buero-vahl"],     # 07:30 Tatort, Becher im Büro
    ],
    11: [  # Achterberg
        None,                              # 22:30–22:33 Funkspruch von Vahl
        ["kf-wohn1"],                      # 23:00 Bett
    ],
    12: [  # Baumann
        ["kf-funk"],                       # 21:50–22:25 Funkgespräch (Funkerin)
        ["kf-funk"],                      # 22:30–22:33 Vahl funkt Achterberg an (von der Lehrkraft bestätigt)
        ["kf-wohn1"],                      # 23:30 Bett
    ],
    13: [  # Demir
        None,                              # 22:38 Nachricht von Ana
        ["kf-wohn1"],                      # 23:15 schläft schon
    ],
    14: [["kf-werkstatt"]],                # Kowalski 20:00–23:00
    15: [  # Roth
        None,                              # 20:30 Treibstoffbericht verschickt
        ["kf-lager"],                      # 21:00–23:00 Lagerkontrolle
    ],
    16: [["kf-sani"]],                     # Sörensen 20:00–23:00
    17: [["kf-funk"] for _ in range(4)],   # Mbeki 22:00–23:15 im Funkcontainer
}

ARGUS_ORTE = [
    ["technik"],      # 21:31 Stromkreis C aus
    ["flur-labor"],   # Badge-Leser Labortrakt-Tür
    ["labor"],        # 22:29 Labor-PC Anmeldung
    ["labor"],        # 22:33 Ordner gelöscht
    ["archiv"],       # 22:30–22:33 Handfunkgerät, Standort Archiv
    ["generator"],    # 22:33 Tür geöffnet
    ["buero-vahl"],   # 22:43 Badge Ruiz
    ["buero-vahl"],   # 22:44 Laptop, USB
    ["kuehlkammer"],  # 22:47 Notknopf
    ["kuehlkammer"],  # 22:49 · 22:52 · 22:58 Notknopf
    ["generator"],    # 22:53 Tür geöffnet
    ["buero-vahl"],   # 23:01 Ordner gelöscht, Tür zu
    ["kuehlkammer"],  # 07:10 Tür geöffnet
]
