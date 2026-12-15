# Station Nordlicht – Tod im Eis

Krimi-Rollenspiel für den Ethikunterricht (Oberstufe, Doppelstunde, 10 oder 11–17 Personen) als Website mit kleinem Live-Server.

- **Spielseite** `/`: QR-Code der Rollenkarte scannen oder den Code eintippen. Reiter unten: Lage · Rolle · Plan · Personen · ARGUS. Nach dem ersten Aufruf funktioniert die Seite auch offline.
- **Lehrkraft-Bereich** `/lehrkraft/`: Steuerpult (ARGUS freischalten, Funkfenster, Nachrichten, Spielende), Spieluhr, Material, Ablauf, Kartenverteilung, Lösung mit Zeitschieber, alle Codes. Er ist von der Spielseite aus nicht verlinkt und bewusst **ohne Anmeldung** (siehe „Lehrkraft-Bereich“ unten).

## Ordner

| Pfad | Inhalt |
| --- | --- |
| `build.py` | baut alles nach `dist/` |
| `config.py` | **Basis-URL** (einzige Stelle) |
| `src/data.py` | Inhalte: Rollen, ARGUS-Updates, ARGUS-Protokoll, Lagebericht, Regeln |
| `src/orte.py` | Räume der Pläne und welche Zeitangabe einer Rolle in welchem Raum spielt |
| `src/laufwege.py` | Laufwege aller Personen 22:20–23:10 für den Zeitschieber der Lösung |
| `LOESUNG.md` | Lösung (erscheint nur im Lehrkraft-Bereich) |
| `src/build_*.py` | Spielseite, Grundrisse, Druckvorlagen, QR-Codes, Lehrkraft-Seite |
| `src/worker.js` | Cloudflare Worker: Schnittstelle `/api/stand` für den Spielstand der laufenden Runde |
| `src/sw.js`, `src/_headers` | Offline-Betrieb, Sicherheits-Header |
| `wrangler.jsonc` | Cloudflare-Einstellungen: Worker, statische Dateien aus `dist/`, Spielstand-Speicher |
| `druck/` | fertiges Druck-PDF und Notfallmappe + Fingerabdruck (werden eingecheckt) |
| `assets/fonts/` | Schriften (selbst gehostet, Lizenzen liegen bei) |
| `tests/` | alle Codes, QR-Codes, Spielseite auf Handy-Größen, Steuerpult, Zeitschieber, Laufwege gegen die Rollentexte, beide PDFs, keine Lösung im öffentlichen Teil |
| `dist/` | Ergebnis (nicht eingecheckt) |

## Lokal bauen und testen

```bash
cd station-nordlicht
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python -m playwright install chromium
python build.py
python -m pytest
```

Die Tests bringen einen eigenen kleinen Server mit, der `/api/stand` nachbildet (`tests/conftest.py`). Mit dem echten Worker ansehen:

```bash
npx wrangler dev
```

Dann <http://localhost:8787/> (Spielseite) bzw. <http://localhost:8787/lehrkraft/>. Der Spielstand liegt dabei nur lokal.

### Basis-URL ändern (z. B. eigene Domain)

1. In `config.py` `DEFAULT_BASE_URL` ändern.
2. `python build.py` ausführen: Das Druck-PDF wird mit den neuen QR-Codes neu erzeugt.
3. `python -m pytest`, dann `config.py` **und** `druck/` committen und pushen.

Cloudflare selbst hat keinen Browser für die PDF-Erzeugung. Passt ein eingechecktes PDF nicht zur Basis-URL oder zu den Inhalten, bricht der Build dort absichtlich ab. So geht nie ein PDF mit falschen QR-Codes oder alten Texten online.

### Inhalte ändern

`src/data.py`, `src/orte.py`, `src/laufwege.py` bzw. `LOESUNG.md` bearbeiten, dann wie oben: `python build.py`, `python -m pytest`, committen (inkl. `druck/`). Die Tests melden, wenn eine Zeitangabe keinem Raum zugeordnet ist oder ein Laufweg nicht zu den Rollentexten passt.

## Veröffentlichen mit Cloudflare Workers (kostenlos, ohne eigene Domain)

Adresse: `https://station-nordlicht.neilrichter.workers.dev/` (`neilrichter` ist die workers.dev-Subdomain des Cloudflare-Kontos). Cloudflare baut und veröffentlicht automatisch bei jedem Push nach `main`.

Die Website besteht aus statischen Dateien (`dist/`) und einem kleinen Worker (`src/worker.js`), der nur für `/api/*` läuft. Er speichert den Spielstand der laufenden Runde in einem Durable Object mit SQLite-Speicher (gibt es auch im kostenlosen Tarif). Es gibt genau eine Runde gleichzeitig.

Einrichtung (einmalig, ist bereits erledigt):

1. Bei <https://dash.cloudflare.com> anmelden (kostenloses Konto).
2. **Workers & Pages** → **Create application** → GitHub verbinden, Zugriff auf `kupferdaechle/school-apps` erlauben, Repository wählen. **Name:** `station-nordlicht`. Er muss genau dem `name` in `wrangler.jsonc` entsprechen.
3. Worker → **Settings** → **Build** → Build-Konfiguration:
   - **Git branch:** `main`
   - **Build command:** `python -m pip install -r requirements.txt && python build.py`
   - **Deploy command:** `npx wrangler deploy`
   - **Root directory (Path):** `station-nordlicht`. Fehlt das, bricht der Build mit „Could not open requirements file“ ab.
   - **Builds for non-production branches:** aus (siehe unten).
   - **Build watch paths:** Include `station-nordlicht/*`. Dann baut Cloudflare nur, wenn sich dieses Spiel ändert.
   - Variablen: keine nötig.
4. Nach `main` pushen bzw. unter **Deployments** den Build neu starten. Im Build-Log steht dann `Druckmaterial_Station_Nordlicht.pdf ist aktuell (QR-Codes → https://station-nordlicht.neilrichter.workers.dev/)`, dasselbe für die Notfallmappe, und am Ende von Wrangler `Deployed station-nordlicht`.

**Arbeitsbranches:** Ist „Builds for non-production branches“ an, versucht Cloudflare auch jeden anderen Branch hochzuladen (`wrangler versions upload`). Das scheitert, weil ein solcher Upload den Spielstand-Speicher nicht einrichten darf. Es ist harmlos (die Live-Seite bleibt unverändert), zeigt bei GitHub aber ein rotes Kreuz am Commit. Abschalten unter Worker → **Settings** → **Build**.

Vorschau- und Versions-Adressen sind in `wrangler.jsonc` abgeschaltet (`"preview_urls": false`): Es gibt nur eine Adresse und einen Spielstand.

Nach einem neuen Deploy zeigen Handys, die die Seite schon offen hatten, die neue Version nach ein- bis zweimal Neuladen (der Service Worker liefert zuerst die gespeicherte Fassung).

### Kontrolle

| Adresse | Erwartet |
| --- | --- |
| `https://station-nordlicht.neilrichter.workers.dev/` | Spielseite |
| `…/#sturm-falke` | Rolle Dr. Maren Okafor |
| `…/lehrkraft/` | Lehrkraft-Bereich |
| `…/api/stand` | Spielstand als JSON |
| `…/gibt-es-nicht` | Seite „Diese Adresse gibt es nicht“ (Status 404) |

## Lehrkraft-Bereich

`/lehrkraft/` hat keine Anmeldung. Das ist eine bewusste Entscheidung: Für das Spiel ist der Schutz nicht wichtig. Wer die Adresse kennt, kann die Lösung lesen und das Steuerpult bedienen.

Was trotzdem gilt (und von den Tests geprüft wird): Die Spielseite verlinkt den Lehrkraft-Bereich nicht, und Lösungstexte stehen nirgends im öffentlichen Teil, auch nicht im Quelltext.

Soll der Bereich später geschützt werden: Cloudflare Access kann den Pfad `/lehrkraft` hinter eine Anmeldung legen (Zero Trust → Access → Applications, eigene Anwendung nur für diesen Pfad, nicht den ganzen Worker sperren). Die Schnittstelle `/api/stand` müssen die Handys aber weiter erreichen. Damit Unbefugte dort nichts umschalten, bräuchte der Worker zusätzlich eine eigene Prüfung für Änderungen, z. B. eine PIN.

## Im Unterricht

- **Vor der Stunde:** Lehrkraft-Bereich öffnen, im Steuerpult „Alles zurücksetzen“. Alle öffnen die Spielseite einmal im WLAN (QR-Code unter „Material“).
- **Rollen:** Rollenkarten verdeckt ziehen, QR-Code scannen, Karten wieder einsammeln.
- **ARGUS** (Minute 35): Variante wählen (10 Personen oder mit Kap Frost) und „Neue Infos freischalten“ drücken. Die Handys zeigen das Update innerhalb von etwa 5 Sekunden.
- **Funkfenster, Nachrichten, Spielende:** ebenfalls im Steuerpult. Die Spieluhr erinnert nur, geschaltet wird immer per Knopf.
- **Kein Netz:** gemeinsamer Ersatzcode für alle (`eisbrecher` mit Kap Frost, `eisbrecher-10` für 10 Personen). Fällt ein Handy ganz aus: Notfallmappe (Rollenblätter, ARGUS-Protokoll, Update-Zettel).

## Offline-Betrieb

- Die Spielseite speichert sich beim ersten Aufruf (Service Worker). Danach öffnen sich Rollen, Plan, Personen und der Ersatzcode auch ohne Netz, im selben Browser auf demselben Gerät. Live-Freischaltungen brauchen Netz.
- Der Lehrkraft-Bereich wird bewusst **nicht** offline gespeichert.
- iPhones/iPads löschen gespeicherte Website-Daten, wenn eine Seite einige Wochen nicht benutzt wurde. Vor jeder Stunde also kurz online öffnen.
