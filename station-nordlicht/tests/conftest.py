"""Gemeinsame Test-Hilfen: frischer Build, lokaler Server wie Cloudflare, Browser."""
import functools
import http.server
import json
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


class Handler(http.server.SimpleHTTPRequestHandler):
    """Statische Dateien wie Cloudflare, dazu /api/stand wie src/worker.js."""
    rules = []
    stand = {"argus": None, "zeit": None}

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
            return self._json(200, Handler.stand)
        return super().do_GET()

    def do_POST(self):
        if self.path.split("?", 1)[0] != "/api/stand":
            return self.send_error(404)
        if not self.headers.get("Content-Type", "").startswith("application/json"):
            return self._json(415, "JSON erwartet")
        try:
            daten = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"null")
            argus = daten["argus"]
        except (ValueError, KeyError, TypeError):
            return self._json(400, "JSON erwartet")
        if argus not in (None, "u", "v"):
            return self._json(400, 'argus muss "u", "v" oder null sein')
        Handler.stand = {"argus": argus, "zeit": int(time.time() * 1000) if argus else None}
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
