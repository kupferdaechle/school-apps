"""Wer war wann wo? Daten für den Zeitschieber der Auflösung (nur Lehrkraft-Bereich).

Abgeleitet aus den Rollentexten (data.py, Räume laut orte.ABEND_ORTE) und der
Lösung (LOESUNG.md, Tabelle „Laufwege“). Hier steht nichts Neues: Jeder sichere
Abschnitt ist durch einen Zeiteintrag belegt (tests/test_laufwege.py prüft das).

LAUFWEGE  Person ("vahl" oder Rollennummer) → Abschnitte (von, bis, raum, nahe, sicher, quelle)
  von, bis  "HH:MM"; der Abschnitt gilt ab „von“ bis vor „bis“
  raum      Raum-id (orte.RAEUME), in dem der Punkt steht
  nahe      Raum-id oder None: Der Punkt rückt im Raum zu diesem Nachbarraum hin,
            z. B. auf dem Flur vor die Kühlkammer (Außenriegel)
  sicher    True: steht so im Text. False: erschlossen, weil der Text nur die
            Zeit davor und danach nennt (z. B. unterwegs); der Punkt ist blasser.
  quelle    Rollennummer, deren Text den Abschnitt belegt (None = eigene Rolle,
            "loesung" = LOESUNG.md)
Regeln: Ein Zeitpunkt („22:48 Zurück ins Büro“) gilt bis zum nächsten Eintrag.
Wer zu einer Zeit keinen Abschnitt hat, hat dort keinen belegten Ort und steht
in der Liste „ohne Ortsangabe“.
"""

VON, BIS = "22:20", "23:10"          # Bereich des Schiebers
RIEGEL = "22:41"                     # Ana schiebt den Außenriegel vor
VAHL = {"name": "Dr. Henrik Vahl", "station": "Nordlicht"}

# Wichtige Momente auf der Leiste des Schiebers (aus LOESUNG.md, Tatfenster und Laufwege)
MOMENTE = [
    ("22:30", "Vahl funkt aus dem Archiv"),
    ("22:40", "Vahl geht in die Kühlkammer"),
    (RIEGEL, "Ana schiebt den Riegel vor"),
    ("22:44", "Lindqvist: Riegel zu"),
    ("22:47", "Notknopf ohne Strom"),
    ("22:50", "Foto: rote Mütze"),
    ("23:06", "Wielicki hört Klopfen"),
]

_ = None
LAUFWEGE = {
    "vahl": [
        ("22:10", "22:22", "buero-vahl", _, True, "loesung"),
        ("22:22", "22:24", "flur-wohn", "krankenstation", False, _),   # unterwegs zur Krankenstation
        ("22:24", "22:27", "krankenstation", _, True, "loesung"),      # Herztabletten bei Sommer
        ("22:27", "22:28", "flur-wohn", "krankenstation", True, "loesung"),  # trifft Brandt
        ("22:28", "22:40", "archiv", _, True, "loesung"),              # Funk 22:30–22:33; Ana sieht ihn 22:40 herauskommen
        ("22:40", "23:11", "kuehlkammer", _, True, "loesung"),
    ],
    1: [  # Okafor
        ("22:15", "22:22", "buero-vahl", _, True, _),
        ("22:22", "22:42", "buero-leitung", _, True, _),
        ("22:42", "22:48", "kueche", _, True, _),
        ("22:48", "23:11", "buero-leitung", _, True, _),
    ],
    2: [  # Larsen
        ("21:35", "22:33", "generator", _, True, _),
        ("22:33", "22:35", "flur-wohn", "messe", True, _),            # Dahl und Haller sehen ihn 22:34
        ("22:35", "22:36", "flur-labor", "flur-wohn", True, _),       # an der Labortrakt-Tür: Brandt
        ("22:36", "22:50", "lagerraum", _, True, _),                  # 22:41 „Klack“
        ("22:50", "22:51", "flur-labor", "buero-vahl", True, _),      # Licht unter Vahls Bürotür
        ("22:51", "22:53", "flur-wohn", "funkraum", True, 8),         # Haller sieht ihn zurückkommen
        ("22:53", "23:11", "generator", _, True, _),
    ],
    3: [  # Ruiz
        ("20:00", "22:39", "zimmer-ruiz", _, True, _),
        ("22:39", "22:40", "flur-wohn", "zimmer-dahl", True, _),      # Dahl kommt ihr entgegen
        ("22:40", "22:41", "flur-labor", "archiv", True, _),          # sieht Vahl in die Kühlkammer gehen
        ("22:41", "22:42", "flur-labor", "kuehlkammer", True, _),     # schiebt den Außenriegel vor
        ("22:42", "22:43", "flur-labor", "buero-vahl", False, _),
        ("22:43", "23:03", "buero-vahl", _, True, _),
        ("23:03", "23:04", "flur-wohn", "kueche", True, _),           # trifft Wielicki
        ("23:04", "23:11", "zimmer-ruiz", _, False, _),               # „zurück nach Westen“, 23:15 Nachricht
    ],
    4: [  # Brandt
        ("21:50", "22:25", "funkraum", _, True, _),
        ("22:25", "22:27", "flur-wohn", "krankenstation", False, _),
        ("22:27", "22:28", "flur-wohn", "krankenstation", True, _),   # trifft Vahl
        ("22:28", "22:35", "labor", _, True, _),
        ("22:35", "22:36", "flur-wohn", "technik", True, _),          # Larsen an der Tür, Torres am Technikraum
        ("22:36", "22:45", "messe", _, True, _),
        ("22:45", "22:49", "kueche", _, True, _),
        ("22:49", "23:11", "messe", _, True, _),
    ],
    5: [  # Sommer
        ("21:00", "22:52", "krankenstation", _, True, _),
        ("22:52", "22:53", "flur-labor", "buero-vahl", True, _),      # hört Tippen
        ("22:53", "22:55", "probenlager", _, True, _),
        ("22:55", "23:11", "krankenstation", _, True, _),
    ],
    6: [  # Wielicki
        ("20:00", "22:30", "kueche", _, True, _),
        ("22:30", "23:03", "zimmer-wielicki", _, True, _),
        ("23:03", "23:04", "flur-wohn", "kueche", True, _),           # trifft Ana
        ("23:04", "23:06", "flur-labor", _, False, _),
        ("23:06", "23:07", "flur-hinten", _, True, _),                # Zigarette, Klopfen
        ("23:07", "23:10", "flur-wohn", _, False, _),
        ("23:10", "23:11", "zimmer-wielicki", _, True, _),
    ],
    7: [  # Lindqvist
        ("20:00", "22:43", "wetterbuero", _, True, _),
        ("22:43", "22:44", "flur-labor", "buero-vahl", True, _),
        ("22:44", "22:45", "flur-labor", "kuehlkammer", True, _),     # Riegel zu
        ("22:45", "22:56", "draussen", _, True, _),                   # 22:50 Foto
        ("22:56", "22:57", "flur-hinten", _, True, _),
        ("22:57", "23:00", "wetterbuero", _, True, _),
        ("23:00", "23:11", "messe", _, True, _),
    ],
    8: [  # Haller
        ("21:50", "22:25", "funkraum", _, True, _),
        ("22:30", "22:50", "messe", _, True, _),
        ("22:50", "22:51", "funkraum", _, True, _),
        ("22:51", "22:52", "flur-wohn", "funkraum", True, _),         # sieht Larsen
        ("22:52", "23:11", "messe", _, True, 4),                      # Brandt: Karten mit Haller ab 22:49
    ],
    9: [  # Dahl
        ("20:00", "22:38", "messe", _, True, _),
        ("22:38", "22:40", "flur-wohn", "zimmer-dahl", True, _),      # Ana kommt ihm entgegen
        ("22:40", "23:11", "zimmer-dahl", _, True, _),
    ],
    10: [  # Torres
        ("22:33", "22:37", "flur-wohn", "technik", True, _),
        ("22:37", "23:11", "zimmer-torres", _, True, _),
    ],
    11: [  # Achterberg
        ("23:00", "23:11", "kf-wohn1", _, True, _),
    ],
    12: [  # Baumann
        ("21:50", "22:25", "kf-funk", _, True, _),
        ("22:25", "22:30", "kf-funk", _, False, _),
        ("22:30", "22:33", "kf-funk", _, True, _),
    ],
    13: [],  # Demir: kein Ort im Zeitraum
    14: [("20:00", "23:00", "kf-werkstatt", _, True, _)],   # Kowalski
    15: [("21:00", "23:00", "kf-lager", _, True, _)],       # Roth
    16: [("20:00", "23:00", "kf-sani", _, True, _)],        # Sörensen
    17: [("22:00", "23:15", "kf-funk", _, True, _)],        # Mbeki
}
