"""Spielseite: lädt ohne fremde Server, läuft offline, passt auf Handy und Tablet."""
import pytest


def open_page(browser, server, hash_="", **ctx):
    context = browser.new_context(**ctx)
    page = context.new_page()
    errors, requests = [], []
    page.on("console", lambda m: m.type == "error" and errors.append(m.text))
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("request", lambda r: requests.append(r.url))
    page.goto(server + hash_)
    page.evaluate("document.fonts.ready")
    return context, page, errors, requests


def test_keine_fremden_server_und_keine_fehler(browser, server):
    context, page, errors, requests = open_page(browser, server, "#sturm-falke")
    assert page.locator("#rolle h2").inner_text() == "Dr. Maren Okafor"
    fremd = [u for u in requests if not u.startswith(server) and not u.startswith("data:")]
    assert fremd == [], f"Anfragen an fremde Server: {fremd}"
    assert errors == [], f"Fehler in der Konsole (z. B. CSP): {errors}"
    assert page.evaluate("document.fonts.check('700 20px \"Barlow Condensed\"')")
    context.close()


def test_offline_nach_erstem_besuch(browser, server):
    context, page, errors, _ = open_page(browser, server)
    page.evaluate("navigator.serviceWorker.ready.then(() => true)")
    page.reload()  # jetzt kontrolliert der Service Worker die Seite
    assert page.evaluate("!!navigator.serviceWorker.controller")

    context.set_offline(True)
    page.goto(server + "#aurora-blau-moewe")
    page.evaluate("document.fonts.ready")
    assert page.locator("#rolle h2").inner_text() == "Ana Ruiz"
    assert page.locator("#server h2").inner_text() == "ARGUS ist wieder online"
    assert page.evaluate("document.fonts.check('500 15px \"IBM Plex Mono\"')"), "Schrift offline nicht geladen"
    # Code-Eingabe (Reiter „Lage“) funktioniert offline weiter
    page.click("#t-lage")
    page.fill("#c", "linse-nebel")
    page.click("#f button")
    assert page.locator("#rolle h2").inner_text() == "Mila Torres"
    # Der Lehrkraft-Bereich wird nie aus dem Speicher geliefert
    with pytest.raises(Exception):
        page.goto(server + "lehrkraft/Grundriss_Kap_Frost.svg")
    assert errors == []
    context.close()


@pytest.mark.parametrize("device", ["iPhone SE", "Pixel 7", "iPad (gen 7)", "iPad (gen 7) landscape"])
def test_mobil_und_tablet_ohne_querscrollen(browser, server, devices, device):
    context, page, errors, _ = open_page(browser, server, "#aurora-eis-kompass", **devices[device])
    page.locator("#server").scroll_into_view_if_needed()
    breite = page.evaluate("document.documentElement.clientWidth")
    for reiter in ["argus", "lage", "rolle", "plan", "personen"]:
        page.click(f"#t-{reiter}")
        inhalt = page.evaluate("document.documentElement.scrollWidth")
        assert inhalt <= breite, f"{device}, {reiter}: Seite ist breiter als der Bildschirm ({inhalt} > {breite})"
        # Die Reiterleiste verdeckt nichts: Das Seitenende liegt über ihr
        page.evaluate("scrollTo(0, document.body.scrollHeight)")
        leiste = page.locator(".tabs").bounding_box()
        letztes = page.locator(f"#p-{reiter} .w").bounding_box()
        assert letztes["y"] + letztes["height"] <= leiste["y"] + 1, f"{device}, {reiter}: Reiterleiste verdeckt Inhalt"
    # Eingabefeld groß genug, damit iOS beim Antippen nicht hineinzoomt
    assert float(page.evaluate("getComputedStyle(document.getElementById('c')).fontSize")[:-2]) >= 16
    assert errors == []
    context.close()

