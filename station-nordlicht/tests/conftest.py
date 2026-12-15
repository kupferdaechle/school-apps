"""Gemeinsame Test-Hilfen: frischer Build, lokaler Server wie Cloudflare, Browser."""
import functools
import http.server
import json
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))


def parse_headers(text):
    """Liest dist/_headers (Cloudflare-Format) in [(muster, [(name, wert)])]."""
    rules = []
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line[0].isspace():
            rules.append((line.strip(), []))
        else:
            name, value = line.strip().split(":", 1)
            rules[-1][1].append((name.strip(), value.strip()))
    return rules


def matches(pattern, path):
    return path.startswith(pattern[:-1]) if pattern.endswith("*") else path == pattern


def leer(nr=0):
    return {"anzahl": None, "argus": False, "zeit": None, "funk": False, "funkZeit": None, "ende": False, "endeZeit": None,
            "nachrichten": [], "nr": nr}


ZIEL = re.compile(r"(alle|nordlicht|kapfrost|beobachter|[1-9]|1[0-9]|2[0-5])")


def normal(stand):
    """Wie normal() in src/worker.js: alter Stand mit argus "u"/"v" wird zu Anzahl + argus true."""
    s = dict(leer(), **stand)
    if s["argus"] in ("u", "v"):
        s["anzahl"] = s["anzahl"] or (17 if s["argus"] == "u" else 10)
        s["argus"] = True
    s["argus"] = s["argus"] is True
    return s


def aendern(stand, daten, jetzt):
    """Wie aendern() in src/worker.js: prüft genau eine Aktion und gibt den neuen Stand zurück (ValueError = 400)."""
    if not isinstance(daten, dict) or len(daten) != 1:
        raise ValueError("Genau eine Aktion senden")
    (art, wert), = daten.items()
    s = dict(stand, nachrichten=list(stand["nachrichten"]))
    if art == "anzahl":
        if not isinstance(wert, int) or isinstance(wert, bool) or not 8 <= wert <= 25:
            raise ValueError("anzahl muss zwischen 8 und 25 liegen")
        s["anzahl"] = wert
    elif art == "argus":
        if not isinstance(wert, bool):
            raise ValueError("argus muss true oder false sein")
        if wert and not s["anzahl"]:
            raise ValueError("Erst einstellen, wie viele mitspielen")
        s["argus"], s["zeit"] = wert, (jetzt if wert else None)
    elif art in ("funk", "ende"):
        if not isinstance(wert, bool):
            raise ValueError(f"{art} muss true oder false sein")
        s[art], s[art + "Zeit"] = wert, (jetzt if wert else None)
    elif art == "nachricht":
        an = wert.get("an") if isinstance(wert, dict) else None
        text = wert.get("text") if isinstance(wert, dict) else None
        text = text.strip() if isinstance(text, str) else ""
        if not isinstance(an, str) or not ZIEL.fullmatch(an):
            raise ValueError("Unbekannter Empfänger")
        if not text or len(text) > 500:
            raise ValueError("Text fehlt oder ist zu lang")
        s["nr"] += 1
        s["nachrichten"] = (s["nachrichten"] + [{"id": s["nr"], "an": an, "text": text, "zeit": jetzt}])[-40:]
    elif art == "loeschen":
        if not isinstance(wert, int) or isinstance(wert, bool):
            raise ValueError("Nachrichtennummer erwartet")
        s["nachrichten"] = [n for n in s["nachrichten"] if n["id"] != wert]
    elif art == "neu":
        if wert is not True:
            raise ValueError("neu muss true sein")
        s = leer(stand["nr"])
    else:
        raise ValueError("Unbekannte Aktion")
    return s


class Handler(http.server.SimpleHTTPRequestHandler):
    """Statische Dateien wie Cloudflare, dazu /api/stand wie src/worker.js."""
    rules = []
    stand = leer()

    def _json(self, code, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.split("?", 1)[0] == "/api/stand":
            return self._json(200, normal(Handler.stand))
        return super().do_GET()

    def do_POST(self):
        if self.path.split("?", 1)[0] != "/api/stand":
            return self.send_error(404)
        if not self.headers.get("Content-Type", "").startswith("application/json"):
            return self._json(415, "JSON erwartet")
        try:
            daten = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"null")
            Handler.stand = aendern(normal(Handler.stand), daten, int(time.time() * 1000))
        except ValueError as e:
            return self._json(400, str(e))
        return self._json(200, Handler.stand)

    def end_headers(self):
        path = self.path.split("?", 1)[0].split("#", 1)[0]
        for pattern, headers in self.rules:
            if matches(pattern, path):
                for name, value in headers:
                    self.send_header(name, value)
        super().end_headers()

    def send_error(self, code, message=None, explain=None):
        """Wie Cloudflare (not_found_handling = 404-page): unbekannte Adressen bekommen dist/404.html."""
        seite = Path(self.directory) / "404.html"
        if code != 404 or not seite.exists():
            return super().send_error(code, message, explain)
        body = seite.read_bytes()
        self.send_response(404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


@pytest.fixture(scope="session")
def dist():
    """Baut dist/ einmal pro Testlauf neu (mit der Basis-URL aus config.py)."""
    subprocess.run([sys.executable, str(ROOT / "build.py")], check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
    return DIST


@pytest.fixture(scope="session")
def server(dist):
    Handler.rules = parse_headers((dist / "_headers").read_text("utf-8"))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(dist)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}/"
    httpd.shutdown()


@pytest.fixture(scope="session")
def pw():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def browser(pw):
    import pdf  # nutzt dieselbe Browser-Suche wie die PDF-Erzeugung

    b = pdf._launch(pw)
    yield b
    b.close()


@pytest.fixture(scope="session")
def devices(pw):
    return pw.devices
