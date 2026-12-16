#!/usr/bin/env python3
"""Baut die komplette Website nach dist/.

    python build.py            normaler Build (auch auf Cloudflare)
    python build.py --pdf-neu  alle PDFs auf jeden Fall neu erzeugen

Rollenkarten, Druck-PDF und Notfallmappe brauchen einen Browser (Playwright/Chromium).
Deshalb liegen die fertigen PDFs im Repository unter druck/, zusammen mit einem
Fingerabdruck ihrer Druckvorlagen (Basis-URL + alle Inhalte). Passt der
Fingerabdruck, wird das PDF nur kopiert. Passt er nicht (z. B. neue Basis-URL), wird es neu
erzeugt; ohne Browser bricht der Build mit einer Anleitung ab, damit nie
QR-Codes mit einer falschen Adresse veröffentlicht werden.
"""
import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

import config  # noqa: E402
import build_page  # noqa: E402
import build_plans  # noqa: E402
import build_print  # noqa: E402
import build_qr  # noqa: E402
import build_teacher  # noqa: E402

DIST = ROOT / "dist"
TMP = ROOT / "build"  # Zwischendateien, nicht im Repository
DRUCK = ROOT / "druck"
PDF_NAME = "Druckmaterial_Station_Nordlicht.pdf"
KARTEN_NAME = "Rollenkarten_QR_Station_Nordlicht.pdf"
NOTFALL_NAME = "Notfallmappe_Station_Nordlicht.pdf"
FINGERPRINT = DRUCK / "fingerabdruck.json"
TEACHER = "lehrkraft"
PLAN_FILES = {"nordlicht": "Grundriss_Station_Nordlicht.svg", "kapfrost": "Grundriss_Kap_Frost.svg"}
FONTS = ROOT / "assets" / "fonts"


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def ensure_pdf(print_html: str, base_url: str, force: bool, name: str = PDF_NAME,
               key: str = "druckvorlage_sha256") -> Path:
    """Sorgt dafür, dass druck/ ein PDF enthält, das genau zu print_html passt."""
    pdf = DRUCK / name
    digest = sha256(print_html)
    old = json.loads(FINGERPRINT.read_text("utf-8")) if FINGERPRINT.exists() else {}
    if not force and pdf.exists() and old.get(key) == digest:
        print(f"  {name} ist aktuell (QR-Codes → {base_url})")
        return pdf

    if force:
        reason = "Neuerzeugung angefordert"
    elif not pdf.exists():
        reason = "kein PDF vorhanden"
    elif old.get("base_url") != base_url:
        reason = f"Basis-URL geändert: {old.get('base_url')} → {base_url}"
    else:
        reason = "Karteninhalte oder Layout geändert"
    print(f"  {name} wird neu erzeugt ({reason}) …")

    html_file = TMP / (Path(name).stem + ".html")
    write(html_file, print_html)
    try:
        import pdf as pdfmod
        DRUCK.mkdir(exist_ok=True)
        pdfmod.html_to_pdf(html_file, pdf)
    except Exception as exc:  # Playwright fehlt oder kein Browser
        raise SystemExit(
            f"\nFEHLER: {name} muss neu erzeugt werden ({reason}),\n"
            f"aber hier steht kein Browser zur Verfügung: {exc}\n\n"
            "So geht's lokal:\n"
            "  pip install -r requirements-dev.txt\n"
            "  python -m playwright install chromium\n"
            "  python build.py\n"
            "Danach den Ordner druck/ committen und pushen.\n"
        )
    old.update({"base_url": base_url, key: digest})
    write(FINGERPRINT, json.dumps(old, indent=2, sort_keys=True) + "\n")
    print(f"  PDF neu erzeugt: {pdf.relative_to(ROOT)}")
    return pdf


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf-neu", action="store_true", help="alle PDFs auf jeden Fall neu erzeugen")
    args = ap.parse_args()

    base_url = config.base_url()
    print(f"Basis-URL: {base_url}")

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()

    # Öffentlicher Spielerbereich
    index_html = build_page.build(base_url)
    write(DIST / "index.html", index_html)
    fonts = [f for _fam, _w, f in build_page.FONTS]
    (DIST / "fonts").mkdir()
    for f in fonts + sorted(p.name for p in FONTS.glob("OFL-*.txt")):
        shutil.copy2(FONTS / f, DIST / "fonts" / f)
    # Service Worker: neue Cache-Version, sobald sich Seite oder Schriften ändern
    assets = ["./"] + [f"fonts/{f}" for f in fonts]
    font_bytes = b"".join((FONTS / f).read_bytes() for f in fonts)
    version = hashlib.sha256(index_html.encode("utf-8") + font_bytes).hexdigest()[:12]
    sw = (ROOT / "src" / "sw.js").read_text("utf-8")
    write(DIST / "sw.js", sw.replace("__CACHE__", f"nordlicht-{version}").replace("__ASSETS__", json.dumps(assets)))
    shutil.copy2(ROOT / "src" / "_headers", DIST / "_headers")
    write(DIST / "404.html", build_page.build_404(base_url))  # für Tippfehler in der Adresse

    # Lehrkraft-Bereich (nicht verlinkt; Lösungen stehen nur hier)
    plans = build_plans.build()
    for key, name in PLAN_FILES.items():
        write(DIST / TEACHER / name, plans[key])
    karten_html, karten_pages = build_print.build_karten(base_url, build_print.font_css(FONTS / "druck"))
    karten = ensure_pdf(karten_html, base_url, args.pdf_neu, KARTEN_NAME, "rollenkarten_sha256")
    shutil.copy2(karten, DIST / TEACHER / KARTEN_NAME)
    print_html, pages = build_print.build(plans, build_print.font_css(FONTS / "druck"))
    pdf = ensure_pdf(print_html, base_url, args.pdf_neu)
    shutil.copy2(pdf, DIST / TEACHER / PDF_NAME)
    notfall_html, notfall_pages = build_print.build_notfall(build_print.font_css(FONTS / "druck"))
    notfall = ensure_pdf(notfall_html, base_url, args.pdf_neu, NOTFALL_NAME, "notfallmappe_sha256")
    shutil.copy2(notfall, DIST / TEACHER / NOTFALL_NAME)
    # Die 17 festen Rollen-QR-Codes einzeln (SVG), als Liste (CSV) und als ZIP
    for name, data in build_qr.build(base_url).items():
        ziel = DIST / TEACHER / (name if name == build_qr.ZIP_NAME else f"qr/{name}")
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_bytes(data)
    write(DIST / TEACHER / "index.html", build_teacher.build(
        base_url=base_url,
        loesung_md=(ROOT / "LOESUNG.md").read_text("utf-8"),
        pages_info=pages,
        pdf_name=PDF_NAME,
        pdf_kb=round(pdf.stat().st_size / 1024),
        notfall=(NOTFALL_NAME, len(notfall_pages), round(notfall.stat().st_size / 1024)),
        karten=(KARTEN_NAME, karten_pages, round(karten.stat().st_size / 1024)),
        qr_zip=build_qr.ZIP_NAME,
        qr_csv="qr/" + build_qr.CSV_NAME,
        plan_files=[(PLAN_FILES["nordlicht"], "Grundriss Station Nordlicht"),
                    (PLAN_FILES["kapfrost"], "Grundriss Außencamp Kap Frost")],
    ))

    files = sorted(p.relative_to(DIST).as_posix() for p in DIST.rglob("*") if p.is_file())
    print(f"Fertig: {len(files)} Dateien in dist/")
    for f in files:
        print("  " + f)


if __name__ == "__main__":
    main()
