"""HTML → PDF mit Playwright (Chromium). Wird nur gebraucht, wenn das
Druck-PDF neu erzeugt werden muss (neue Basis-URL oder geänderte Daten)."""
import os
from pathlib import Path

# Falls `python -m playwright install chromium` nicht gelaufen ist, werden
# diese vorhandenen Browser probiert (oder CHROME_PATH=/pfad/zum/chrome setzen).
FALLBACK_BROWSERS = [
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]


def _launch(p):
    exe = os.environ.get("CHROME_PATH")
    if exe:
        return p.chromium.launch(executable_path=exe)
    try:
        return p.chromium.launch()
    except Exception:
        for exe in FALLBACK_BROWSERS:
            if Path(exe).exists():
                return p.chromium.launch(executable_path=exe)
        raise


def html_to_pdf(html_path: Path, pdf_path: Path) -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = _launch(p)
        page = browser.new_page()
        page.goto(Path(html_path).resolve().as_uri())
        page.evaluate("document.fonts.ready.then(() => true)")
        page.wait_for_timeout(500)
        page.pdf(path=str(pdf_path), prefer_css_page_size=True, print_background=True)
        browser.close()
