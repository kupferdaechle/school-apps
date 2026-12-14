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

## Veröffentlichen mit Cloudflare Pages (kostenlos, ohne eigene Domain)

**Hinweis:** Das GitHub-Repository ist öffentlich, `LOESUNG.md` und alle Rollen sind dort lesbar. Der Schutz unten gilt nur für die Website. Soll auch der Quelltext geheim bleiben, das Repository auf privat stellen; Cloudflare Pages funktioniert auch damit.

1. Bei <https://dash.cloudflare.com> anmelden (kostenloses Konto).
2. **Workers & Pages** → **Create application** → oben den Reiter **Pages** wählen → **Import an existing Git repository**.
   Achtung: Ohne den Reiter „Pages“ legt Cloudflare einen *Worker* an. Dessen Build endet mit `npx wrangler deploy` und dem Fehler „Could not detect a directory containing static files“. So einen Worker unter **Workers & Pages** → Worker auswählen → **Settings** → ganz unten löschen und neu mit dem Reiter **Pages** anfangen.
3. **GitHub** wählen, Cloudflare den Zugriff auf `kupferdaechle/school-apps` erlauben (es reicht, nur dieses Repository freizugeben), Repository wählen → **Begin setup**.
4. **Set up builds and deployments**:
   - **Project name:** `station-nordlicht` (daraus wird die Adresse `station-nordlicht.pages.dev`)
   - **Production branch:** `main` (der Branch muss auf GitHub schon existieren)
   - **Framework preset:** None
   - **Build command:** `python -m pip install -r requirements.txt && python build.py`
   - **Build output directory:** `dist`
   - **Root directory (advanced) → Path:** `station-nordlicht`
   - Umgebungsvariablen: keine nötig (Python 3.13.3 kommt aus `.python-version`; getestet auch mit 3.11.5)
5. **Save and Deploy**. Im Build-Log sollte stehen: `Druck-PDF ist aktuell (QR-Codes → https://station-nordlicht.pages.dev/)`.
6. **Adresse prüfen:** Ist der Name schon vergeben, hängt Cloudflare etwas an (z. B. `station-nordlicht-abc.pages.dev`). Dann die Basis-URL wie oben ändern, PDF neu erzeugen, pushen.
7. Empfohlen für das Monorepo: **Settings → Builds → Build watch paths**, Include: `station-nordlicht/*`. Dann baut Cloudflare nur, wenn sich dieses Spiel ändert.
8. **Sofort danach** den Lehrkraft-Bereich schützen (nächster Abschnitt). Bis dahin ist `/lehrkraft/` öffentlich.

## Lehrkraft-Bereich mit Cloudflare Access schützen

Cloudflare Access (Teil von „Zero Trust“, kostenlos bis 50 Personen) zeigt vor `/lehrkraft/` eine Anmeldung. Nur freigegebene Personen kommen hinein. Neue Zero-Trust-Konten melden standardmäßig mit dem eigenen Cloudflare-Konto an; die Anmeldung per Code an die E-Mail-Adresse (One-time PIN) muss man erst hinzufügen (Schritt 5). Beim ersten Öffnen von Zero Trust wählt man einen Team-Namen und den **Zero Trust Free plan**. Cloudflare verlangt dabei auch für den kostenlosen Plan Zahlungsangaben (laut Cloudflare-Doku wird nichts abgebucht).

Die Schritte folgen der Cloudflare-Anleitung „Enable Access on your *.pages.dev domain“ (Pages → Known issues):

1. **Workers & Pages** → Projekt `station-nordlicht` → **Settings** → **General** → **Enable access policy**.
   Das schützt zunächst nur die Vorschau-Adressen (`*.station-nordlicht.pages.dev`), nicht die Hauptadresse.
2. Bei der neuen Access-Richtlinie auf **Manage** klicken. Es öffnet sich Zero Trust → **Access controls** → **Applications** → das Projekt auswählen → **Configure**.
3. Unter **Public hostname**:
   - im Feld **Subdomain** das `*` löschen,
   - im Feld **Path** `lehrkraft` eintragen,
   - ggf. **Application name** ändern (z. B. `Nordlicht Lehrkraft`), sonst meldet Cloudflare einen Namenskonflikt,
   - **Save**.
   Jetzt ist `station-nordlicht.pages.dev/lehrkraft` mit allem darunter geschützt, die Spielseite bleibt öffentlich.
4. Zurück zum Pages-Projekt → **Settings** → **General** → **Enable access policy** noch einmal auswählen. Damit sind auch die Vorschau-Adressen wieder geschützt (dort liegt ebenfalls ein `/lehrkraft/`!).
   Unter Zero Trust → Access controls → Applications müssen jetzt **zwei** Anwendungen stehen: eine für `station-nordlicht.pages.dev/lehrkraft` und eine für `*.station-nordlicht.pages.dev`.
5. Anmeldung per Code einrichten (die Lehrkraft braucht dann kein Cloudflare-Konto): Zero Trust → **Integrations** → **Identity providers** → **Add new identity provider** → **One-time PIN**.
6. In **beiden** Anwendungen:
   - unter **Policies**: Aktion **Allow**, Regel **Include → Emails** mit der E-Mail-Adresse der Lehrkraft (weitere Personen bei Bedarf dazu),
   - unter **Login methods**: **One-time PIN** anhaken.
7. Vorschau-Adressen abschalten: **Workers & Pages** → `station-nordlicht` → **Settings** → **Builds** → **Branch control** → **Preview branches: None**. Dann geht nur `main` online; Arbeitsbranches erzeugen keine weiteren Adressen mit Lehrkraft-Bereich.

### Kontrolle (in einem privaten Browserfenster, nicht angemeldet)

| Adresse | Erwartet |
| --- | --- |
| `https://station-nordlicht.pages.dev/` | Spielseite |
| `https://station-nordlicht.pages.dev/#sturm-falke` | Rolle Dr. Maren Okafor |
| `…/lehrkraft/`, `…/lehrkraft`, `…/lehrkraft/index.html` | **Anmeldeseite** von Cloudflare Access |
| `…/lehrkraft/Druckmaterial_Station_Nordlicht.pdf` | **Anmeldeseite** |
| `…/LEHRKRAFT/` (Großbuchstaben) | Spielseite oder Fehler, **nie** der Lehrkraft-Bereich |
| Vorschau-Adresse, z. B. `https://<branch>.station-nordlicht.pages.dev/` | **Anmeldeseite** oder Fehlerseite (keine Vorschau vorhanden) |

Zeigt eine dieser Adressen ohne Anmeldung den Lehrkraft-Bereich, ist der Schutz nicht richtig eingerichtet. Dann bitte nicht weiter teilen, sondern zuerst die Schritte oben prüfen.

### Eigene Domain später

Unter Pages → **Custom domains** hinzufügen. Danach in Zero Trust → Access controls → Applications → **Create new application** → **Self-hosted and private** → **Add public hostname** eine weitere Anwendung für `deine-domain/lehrkraft` anlegen (gleiche Policy), und die Basis-URL ändern (PDF neu erzeugen).

## Warum nicht GitHub Pages?

GitHub Pages kann keinen Teil einer Seite hinter eine Anmeldung legen (das gibt es nur bei GitHub Enterprise). `/lehrkraft/` wäre dort öffentlich. Außerdem braucht GitHub Pages aus einem privaten Repository ein kostenpflichtiges Konto. Mit Cloudflare Pages + Access ist beides kostenlos und ohne eigene Domain möglich.

## Offline-Betrieb

- Die Spielseite speichert sich beim ersten Aufruf (Service Worker). Danach öffnen sich Rollen- und Server-Codes auch ohne Netz, im selben Browser auf demselben Gerät.
- Darum zu Beginn alle die Seite einmal im WLAN öffnen lassen (QR-Code im Lehrkraft-Bereich).
- Der Lehrkraft-Bereich wird bewusst **nicht** offline gespeichert.
- iPhones/iPads löschen gespeicherte Website-Daten, wenn eine Seite einige Wochen nicht benutzt wurde. Vor jeder Stunde also kurz online öffnen.
