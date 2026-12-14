# Station Nordlicht – Tod im Eis

Krimi-Rollenspiel für den Ethikunterricht (Oberstufe, Doppelstunde, 10 oder 11–17 Personen) als statische Website.

- **Spielerbereich** `/`: Code eintippen oder QR-Code scannen, dann erscheint die eigene Rolle bzw. das Server-Update. Nach dem ersten Aufruf funktioniert die Seite auch offline.
- **Lehrkraft-Bereich** `/lehrkraft/`: Ablauf mit Spieluhr, Kartenverteilung, Lösung, Druck-PDF und Grundrisse. **Muss mit Cloudflare Access geschützt werden** (Anleitung unten).

## Ordner

| Pfad | Inhalt |
| --- | --- |
| `build.py` | baut alles nach `dist/` |
| `config.py` | **Basis-URL** (einzige Stelle) |
| `src/data.py` | alle Inhalte: Rollen, Server-Updates, ARGUS-Protokoll, Lagebericht, Regeln |
| `LOESUNG.md` | Lösung (erscheint nur im Lehrkraft-Bereich) |
| `src/build_*.py` | Spielseite, Grundrisse, Druckvorlage, Lehrkraft-Seite |
| `src/sw.js`, `src/_headers` | Offline-Betrieb, Cloudflare-Header |
| `wrangler.jsonc` | Cloudflare-Worker: liefert `dist/` aus, keine Vorschau-Adressen |
| `druck/` | fertiges Druck-PDF + Fingerabdruck (wird eingecheckt) |
| `assets/fonts/` | Schriften (selbst gehostet, Lizenzen liegen bei) |
| `tests/` | prüft alle 44 Codes, alle QR-Codes im PDF, Offline-Betrieb, keine Lösung im öffentlichen Teil |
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

Ansehen: `python -m http.server -d dist 8000`, dann <http://localhost:8000/> bzw. <http://localhost:8000/lehrkraft/>.

### Basis-URL ändern (z. B. eigene Domain)

1. In `config.py` `DEFAULT_BASE_URL` ändern.
2. `python build.py` ausführen: Das Druck-PDF wird mit den neuen QR-Codes neu erzeugt.
3. `python -m pytest`, dann `config.py` **und** `druck/` committen und pushen.

Cloudflare selbst hat keinen Browser für die PDF-Erzeugung. Passt das eingecheckte PDF nicht zur Basis-URL oder zu den Inhalten, bricht der Build dort absichtlich ab. So geht nie ein PDF mit falschen QR-Codes online.

### Inhalte ändern

`src/data.py` bzw. `LOESUNG.md` bearbeiten, dann wie oben: `python build.py`, `python -m pytest`, committen (inkl. `druck/`).

## Veröffentlichen mit Cloudflare Workers (kostenlos, ohne eigene Domain)

Die Website ist ein Worker ohne eigenen Code: `wrangler.jsonc` sagt Cloudflare nur, dass der Ordner `dist/` ausgeliefert wird. Die Adresse lautet `https://station-nordlicht.neilrichter.workers.dev/` (`neilrichter` ist die workers.dev-Subdomain des Cloudflare-Kontos).

**Hinweis:** Das GitHub-Repository ist öffentlich, `LOESUNG.md` und alle Rollen sind dort lesbar. Der Schutz unten gilt nur für die Website. Soll auch der Quelltext geheim bleiben, das Repository auf privat stellen; Cloudflare funktioniert auch damit.

**Reihenfolge:** Erst die Adresse eintragen, dann den Lehrkraft-Bereich schützen und erst danach den ersten Build laufen lassen. So ist `/lehrkraft/` zu keinem Zeitpunkt öffentlich.

1. Bei <https://dash.cloudflare.com> anmelden (kostenloses Konto).
2. Worker anlegen (falls noch nicht geschehen): **Workers & Pages** → **Create application** → GitHub verbinden, Cloudflare den Zugriff auf `kupferdaechle/school-apps` erlauben (nur dieses Repository reicht), Repository wählen. **Name:** `station-nordlicht`. Er muss genau dem `name` in `wrangler.jsonc` entsprechen.
3. **Adresse ablesen:** Worker `station-nordlicht` → **Settings** → **Domains & Routes** → Zeile `workers.dev`. Dort steht `station-nordlicht.neilrichter.workers.dev`. Diese Adresse ist als Basis-URL eingetragen; bei einer anderen Adresse sie neu eintragen (siehe „Basis-URL ändern“: `config.py`, PDF neu erzeugen, pushen).
4. **Build-Einstellungen:** Worker → **Settings** → **Build** → Build-Konfiguration bearbeiten:
   - **Git branch:** `main`
   - **Build command:** `python -m pip install -r requirements.txt && python build.py`
   - **Deploy command:** `npx wrangler deploy`
   - **Root directory (Path):** `station-nordlicht`. Fehlt das, läuft der Build im Hauptordner des Repositorys und bricht mit „Could not open requirements file“ ab.
   - **Builds for non-production branches:** aus. Arbeitsbranches sollen nichts veröffentlichen.
   - **Build watch paths:** Include `station-nordlicht/*`. Dann baut Cloudflare nur, wenn sich dieses Spiel ändert.
   - Variablen: keine nötig (Python 3.13.3 kommt aus `.python-version`).
5. Den Lehrkraft-Bereich schützen (nächster Abschnitt).
6. Erst jetzt nach `main` pushen bzw. unter **Deployments** den Build neu starten. Im Build-Log sollte stehen: `Druck-PDF ist aktuell (QR-Codes → https://station-nordlicht.neilrichter.workers.dev/)` und am Ende von Wrangler `Deployed station-nordlicht` mit derselben Adresse.

Vorschau- und Versions-Adressen sind in `wrangler.jsonc` abgeschaltet (`"preview_urls": false`). Dort läge sonst ein zweiter, ungeschützter Lehrkraft-Bereich. Kontrolle: Worker → **Settings** → **Domains & Routes**, die Zeile für Preview- bzw. Version-URLs muss **deaktiviert** sein.

## Lehrkraft-Bereich mit Cloudflare Access schützen

Cloudflare Access (Teil von „Zero Trust“, kostenlos bis 50 Personen) zeigt vor `/lehrkraft/` eine Anmeldung. Nur freigegebene Personen kommen hinein. Neue Zero-Trust-Konten melden standardmäßig mit dem eigenen Cloudflare-Konto an; die Anmeldung per Code an die E-Mail-Adresse (One-time PIN) muss man erst hinzufügen (Schritt 1). Beim ersten Öffnen von Zero Trust wählt man einen Team-Namen und den **Zero Trust Free plan**. Cloudflare verlangt dabei auch für den kostenlosen Plan Zahlungsangaben (laut Cloudflare-Doku wird nichts abgebucht).

**Achtung:** Nicht den Reiter **Access** im Worker („Protect this Worker behind Access“) und nicht „Enable Cloudflare Access“ bei `workers.dev` benutzen. Beides sperrt den **ganzen** Worker, also auch die Spielseite für die Schülerinnen und Schüler. Geschützt wird nur der Pfad `/lehrkraft`, mit einer eigenen Anwendung:

1. Anmeldung per Code einrichten (die Lehrkraft braucht dann kein Cloudflare-Konto): Zero Trust → **Integrations** → **Identity providers** → **Add new identity provider** → **One-time PIN**.
2. Zero Trust → **Access controls** → **Applications** → **Create new application** → **Self-hosted and private**.
3. **Add public hostname**:
   - Steht `neilrichter.workers.dev` in der Liste **Domain**: **Subdomain** `station-nordlicht`, **Domain** `neilrichter.workers.dev`, **Path** `lehrkraft`.
   - Sonst **Switch to custom input**: **Hostname** `station-nordlicht.neilrichter.workers.dev`, **Path** `lehrkraft`.
   - **Application name** z. B. `Nordlicht Lehrkraft`.
4. **Policies:** Aktion **Allow**, Regel **Include → Emails** mit der E-Mail-Adresse der Lehrkraft (weitere Personen bei Bedarf dazu).
5. **Login methods:** **One-time PIN** anhaken. Dann speichern.

Damit ist `station-nordlicht.neilrichter.workers.dev/lehrkraft` mit allem darunter geschützt, die Spielseite bleibt öffentlich.

### Kontrolle (in einem privaten Browserfenster, nicht angemeldet)

| Adresse | Erwartet |
| --- | --- |
| `https://station-nordlicht.neilrichter.workers.dev/` | Spielseite |
| `https://station-nordlicht.neilrichter.workers.dev/#sturm-falke` | Rolle Dr. Maren Okafor |
| `…/lehrkraft/`, `…/lehrkraft`, `…/lehrkraft/index.html` | **Anmeldeseite** von Cloudflare Access |
| `…/lehrkraft/Druckmaterial_Station_Nordlicht.pdf` | **Anmeldeseite** |
| `…/%6Cehrkraft/` (verschlüsselt geschriebenes „l“) | **Anmeldeseite** (Cloudflare leitet erst auf `/lehrkraft/` um) |
| `…/LEHRKRAFT/` (Großbuchstaben) | Fehler 404, **nie** der Lehrkraft-Bereich |

Zeigt eine dieser Adressen ohne Anmeldung den Lehrkraft-Bereich, ist der Schutz nicht richtig eingerichtet. Dann bitte nicht weiter teilen, sondern zuerst die Schritte oben prüfen.

### Eigene Domain später

Worker → **Settings** → **Domains & Routes** → **Add** → **Custom domain**. Danach in Zero Trust → Access controls → Applications eine weitere Anwendung für `deine-domain/lehrkraft` anlegen (gleiche Policy), und die Basis-URL ändern (PDF neu erzeugen).

## Warum nicht GitHub Pages?

GitHub Pages kann keinen Teil einer Seite hinter eine Anmeldung legen (das gibt es nur bei GitHub Enterprise). `/lehrkraft/` wäre dort öffentlich. Außerdem braucht GitHub Pages aus einem privaten Repository ein kostenpflichtiges Konto. Mit Cloudflare Workers + Access ist beides kostenlos und ohne eigene Domain möglich.

## Offline-Betrieb

- Die Spielseite speichert sich beim ersten Aufruf (Service Worker). Danach öffnen sich Rollen- und Server-Codes auch ohne Netz, im selben Browser auf demselben Gerät.
- Darum zu Beginn alle die Seite einmal im WLAN öffnen lassen (QR-Code im Lehrkraft-Bereich).
- Der Lehrkraft-Bereich wird bewusst **nicht** offline gespeichert.
- iPhones/iPads löschen gespeicherte Website-Daten, wenn eine Seite einige Wochen nicht benutzt wurde. Vor jeder Stunde also kurz online öffnen.
