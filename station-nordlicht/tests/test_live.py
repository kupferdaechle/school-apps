"""Live-Freischaltung: Die Lehrkraft drückt einen Knopf, die Handys zeigen
ARGUS mit „Neu nur für dich“. Der Test-Server bildet /api/stand wie
src/worker.js nach (conftest.Handler)."""
import json
import urllib.request

import pytest
from playwright.sync_api import expect

from conftest import Handler, leer
from data import UPD


@pytest.fixture(autouse=True)
def neue_runde():
    Handler.stand = leer()
    yield
    Handler.stand = leer()


@pytest.fixture()
def neu(browser):
    """Öffnet je Aufruf einen eigenen Browser (wie ein eigenes Handy)."""
    offen = []

    def oeffnen(url):
        context = browser.new_context(reduced_motion="reduce")
        page = context.new_page()
        page.fehler = []
        page.on("pageerror", lambda e: page.fehler.append(str(e)))
        page.on("dialog", lambda d: d.accept())  # Rückfragen der Lehrkraft-Seite bestätigen
        page.goto(url)
        offen.append((context, page))
        return page

    yield oeffnen
    for context, page in offen:
        assert page.fehler == [], page.fehler
        context.close()


def api(server, methode="GET", daten=None, typ="application/json"):
    req = urllib.request.Request(server + "api/stand", method=methode,
                                 data=None if daten is None else json.dumps(daten).encode(),
                                 headers={"Content-Type": typ} if daten is not None else {})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, None


def jetzt_fragen(page):
    """Statt bis zu 5 s zu warten: wie beim Zurückkehren in den Browser sofort nachfragen."""
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")


def test_schnittstelle(server):
    assert api(server) == (200, leer())
    code, stand = api(server, "POST", {"argus": "u"})
    assert code == 200 and stand["argus"] == "u" and stand["zeit"] > 0
    assert api(server, "POST", {"argus": "x"})[0] == 400
    assert api(server, "POST", {"argus": "u"}, typ="text/plain")[0] == 415
    assert api(server, "POST", {"argus": None}) == (200, leer())


def test_schnittstelle_steuerpult(server):
    code, s = api(server, "POST", {"funk": True})
    assert code == 200 and s["funk"] is True and s["funkZeit"] > 0
    code, s = api(server, "POST", {"ende": True})
    assert s["ende"] is True and s["funk"] is True, "Aktionen ändern nur ihren eigenen Teil"
    code, s = api(server, "POST", {"nachricht": {"an": "alle", "text": "  Hallo  "}})
    assert s["nachrichten"] == [{"id": 1, "an": "alle", "text": "Hallo", "zeit": s["nachrichten"][0]["zeit"]}]
    code, s = api(server, "POST", {"nachricht": {"an": "4", "text": "Nur Brandt"}})
    assert [m["id"] for m in s["nachrichten"]] == [1, 2]
    code, s = api(server, "POST", {"loeschen": 1})
    assert [m["text"] for m in s["nachrichten"]] == ["Nur Brandt"]
    # Ungültiges wird abgelehnt und ändert nichts
    for falsch in ({"funk": "ja"}, {"ende": 1}, {"nachricht": {"an": "lehrer", "text": "x"}},
                   {"nachricht": {"an": "alle", "text": "   "}}, {"nachricht": {"an": "alle", "text": "x" * 501}},
                   {"funk": True, "ende": True}, {}, {"loeschen": "2"}, {"neu": False}, {"gibtsnicht": 1}, [1]):
        assert api(server, "POST", falsch)[0] == 400, falsch
    assert api(server)[1] == s
    # Neue Runde: alles auf Anfang, die Nummern laufen weiter
    code, s = api(server, "POST", {"neu": True})
    assert s == leer(2)
    assert api(server, "POST", {"nachricht": {"an": "alle", "text": "x"}})[1]["nachrichten"][0]["id"] == 3


def test_knopf_bei_der_lehrkraft_schaltet_handy_frei(neu, server):
    handy = neu(server + "#blau-moewe")
    handy.click("#t-argus")
    assert "ARGUS ist offline" in handy.locator("#p-argus").inner_text()
    handy.click("#t-rolle")

    lk = neu(server + "lehrkraft/")
    knopf = lk.locator("#lv-go")
    expect(lk.locator("#lv-st")).to_contain_text("Bitte zuerst auswählen")
    assert knopf.is_disabled(), "ohne Auswahl der Spielerzahl nicht freischaltbar"
    lk.check('input[name="var"][value="u"]')
    knopf.click()
    expect(lk.locator("#lv-st")).to_contain_text("Freigeschaltet um")
    assert knopf.is_disabled() and knopf.inner_text() == "Freigeschaltet ✓"
    assert Handler.stand["argus"] == "u"

    # Das Handy merkt es von selbst (fragt alle 5 s)
    handy.locator("#toast").wait_for(state="visible", timeout=8000)
    assert handy.locator("#t-argus").get_attribute("class") == "neu"
    handy.click("#toast button")
    assert handy.locator("#server .blk p").inner_text() == UPD[3]["u"]
    assert handy.locator("#server .goal p").inner_text() == UPD[3]["ziel"]
    assert handy.locator("#toast").is_hidden()
    # Neu laden: kein zweiter Hinweis, ARGUS bleibt frei
    handy.reload()
    jetzt_fragen(handy)
    handy.wait_for_timeout(300)
    assert handy.locator("#toast").is_hidden()
    assert handy.locator("#server").count() == 1


@pytest.mark.parametrize("variante", ["u", "v"])
def test_variante(neu, server, variante):
    nord = neu(server + "#frost-anker")      # N04 Brandt: eigener Text für das 10er-Spiel
    kap = neu(server + "#kamera-fuchs")      # K17 Mbeki: hat nur den Kap-Frost-Text
    api(server, "POST", {"argus": variante})
    for page in (nord, kap):
        jetzt_fragen(page)
        page.locator("#toast").wait_for(state="visible")
        page.click("#t-argus")
    assert UPD[4]["v"] != UPD[4]["u"]
    assert nord.locator("#server .blk p").inner_text() == UPD[4][variante]
    assert kap.locator("#server .blk p").inner_text() == UPD[17]["u"]


def test_zuruecksetzen(neu, server):
    api(server, "POST", {"argus": "u"})
    handy = neu(server + "#nord-lampe")
    handy.locator("#toast").wait_for(state="visible")
    lk = neu(server + "lehrkraft/")
    expect(lk.locator("#lv-reset")).to_be_enabled()
    lk.click("#lv-reset")
    expect(lk.locator("#lv-st")).to_contain_text("noch offline")
    assert Handler.stand["argus"] is None
    jetzt_fragen(handy)
    expect(handy.locator("#server")).to_have_count(0)
    handy.click("#t-argus")
    assert "ARGUS ist offline" in handy.locator("#p-argus").inner_text()
    assert handy.locator("#toast").is_hidden()


def test_server_karte_bleibt_als_ersatz(neu, server):
    """Wer einen ARGUS-Einzelcode eintippt (alte Server-Karte), behält ARGUS, auch wenn live nichts frei ist."""
    handy = neu(server + "#aurora-wind-feder")
    jetzt_fragen(handy)
    handy.wait_for_timeout(300)
    assert handy.locator("#server .blk p").inner_text() == UPD[7]["u"]


def test_ohne_rolle_keine_abfragen(browser, server):
    context = browser.new_context()
    page = context.new_page()
    anfragen = []
    page.on("request", lambda r: "/api/" in r.url and anfragen.append(r.url))
    page.goto(server)
    jetzt_fragen(page)
    page.wait_for_timeout(300)
    assert anfragen == []
    page.goto(server + "#linse-nebel")
    page.wait_for_timeout(300)
    assert len(anfragen) >= 1
    context.close()


def test_lehrkraft_seite_ohne_verbindung(browser, server):
    context = browser.new_context()
    page = context.new_page()
    page.route("**/api/stand", lambda route: route.abort())
    page.goto(server + "lehrkraft/")
    expect(page.locator("#lv-st")).to_contain_text("Keine Verbindung")
    assert page.locator("#lv-go").is_disabled()
    context.close()
