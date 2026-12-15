"""Live-Freischaltung: Die Lehrkraft drückt einen Knopf, die Handys zeigen
ARGUS mit „Neu nur für dich“. Der Test-Server bildet /api/stand wie
src/worker.js nach (conftest.Handler)."""
import json
import urllib.request

import pytest
from playwright.sync_api import expect

import besetzung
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
    assert api(server, "POST", {"argus": True})[0] == 400, "ARGUS erst, wenn die Anzahl steht"
    code, stand = api(server, "POST", {"anzahl": 14})
    assert code == 200 and stand["anzahl"] == 14 and stand["argus"] is False
    code, stand = api(server, "POST", {"argus": True})
    assert code == 200 and stand["argus"] is True and stand["zeit"] > 0
    for falsch in ({"argus": "u"}, {"argus": None}, {"anzahl": 7}, {"anzahl": 26}, {"anzahl": "12"},
                   {"anzahl": 12.5}, {"anzahl": None}, {"anzahl": True}):
        assert api(server, "POST", falsch)[0] == 400, falsch
    assert api(server, "POST", {"argus": True}, typ="text/plain")[0] == 415
    code, stand = api(server, "POST", {"argus": False})
    assert stand == dict(leer(), anzahl=14)


@pytest.mark.parametrize("alt, anzahl", [("u", 17), ("v", 10)])
def test_alter_stand_wird_umgerechnet(server, alt, anzahl):
    """Steht im Spielstand noch argus "u"/"v" (vor der variablen Anzahl), gilt das als 17 bzw. 10."""
    Handler.stand = dict(leer(), argus=alt, zeit=5)
    code, s = api(server)
    assert s["argus"] is True and s["anzahl"] == anzahl and s["zeit"] == 5
    code, s = api(server, "POST", {"funk": True})
    assert s["argus"] is True and s["anzahl"] == anzahl


def test_schnittstelle_steuerpult(server):
    code, s = api(server, "POST", {"funk": True})
    assert code == 200 and s["funk"] is True and s["funkZeit"] > 0
    code, s = api(server, "POST", {"ende": True})
    assert s["ende"] is True and s["funk"] is True, "Aktionen ändern nur ihren eigenen Teil"
    code, s = api(server, "POST", {"nachricht": {"an": "alle", "text": "  Hallo  "}})
    assert s["nachrichten"] == [{"id": 1, "an": "alle", "text": "Hallo", "zeit": s["nachrichten"][0]["zeit"]}]
    code, s = api(server, "POST", {"nachricht": {"an": "4", "text": "Nur Brandt"}})
    assert [m["id"] for m in s["nachrichten"]] == [1, 2]
    code, s = api(server, "POST", {"nachricht": {"an": "beobachter", "text": "Beob"}})
    code, s = api(server, "POST", {"loeschen": 3})
    code, s = api(server, "POST", {"loeschen": 1})
    assert [m["text"] for m in s["nachrichten"]] == ["Nur Brandt"]
    # Ungültiges wird abgelehnt und ändert nichts
    for falsch in ({"funk": "ja"}, {"ende": 1}, {"nachricht": {"an": "lehrer", "text": "x"}},
                   {"nachricht": {"an": "alle", "text": "   "}}, {"nachricht": {"an": "alle", "text": "x" * 501}},
                   {"funk": True, "ende": True}, {}, {"loeschen": "2"}, {"neu": False}, {"gibtsnicht": 1}, [1],
                   {"nachricht": {"an": "26", "text": "x"}}, {"nachricht": {"an": "0", "text": "x"}}):
        assert api(server, "POST", falsch)[0] == 400, falsch
    assert api(server)[1] == s
    # Neue Runde: alles auf Anfang, die Nummern laufen weiter
    api(server, "POST", {"anzahl": 9})
    code, s = api(server, "POST", {"neu": True})
    assert s == leer(3), "auch die Anzahl ist wieder offen"
    assert api(server, "POST", {"nachricht": {"an": "alle", "text": "x"}})[1]["nachrichten"][0]["id"] == 4


def test_knopf_bei_der_lehrkraft_schaltet_handy_frei(neu, server):
    handy = neu(server + "#blau-moewe")
    handy.click("#t-argus")
    assert "ARGUS ist offline" in handy.locator("#p-argus").inner_text()
    handy.click("#t-rolle")

    lk = neu(server + "lehrkraft/")
    lk.evaluate("localStorage.clear()")
    lk.reload()
    knopf = lk.locator("#lv-go")
    expect(lk.locator("#lv-st")).to_contain_text("Bitte zuerst die Anzahl übernehmen")
    assert knopf.is_disabled(), "ohne Anzahl nicht freischaltbar"
    assert lk.locator("#anz-go").is_disabled(), "ohne Zahl nichts zu übernehmen"
    lk.fill("#anz", "15")
    lk.press("#anz", "Enter")
    expect(lk.locator("#anz-st")).to_contain_text("Eingestellt: 15 Personen")
    assert Handler.stand["anzahl"] == 15
    expect(lk.locator("#ersatz")).to_have_text("eisbrecher-15")
    knopf.click()
    expect(lk.locator("#lv-st")).to_contain_text("Freigeschaltet um")
    expect(lk.locator("#lv-st")).to_contain_text("für 15 Personen")
    assert knopf.is_disabled() and knopf.inner_text() == "Freigeschaltet ✓"
    assert Handler.stand["argus"] is True

    # Das Handy merkt es von selbst (fragt alle 5 s)
    handy.locator("#toast").wait_for(state="visible", timeout=8000)
    assert handy.locator("#t-argus").get_attribute("class") == "neu"
    handy.click("#toast button")
    assert handy.locator("#server .blk p").inner_text() == besetzung.update_text(3, 15)
    assert handy.locator("#server .goal p").inner_text() == UPD[3]["ziel"]
    assert handy.locator("#toast").is_hidden()
    # Neu laden: kein zweiter Hinweis, ARGUS bleibt frei
    handy.reload()
    jetzt_fragen(handy)
    handy.wait_for_timeout(300)
    assert handy.locator("#toast").is_hidden()
    assert handy.locator("#server").count() == 1


@pytest.mark.parametrize("anzahl", [8, 10, 12, 13, 17, 25])
def test_texte_passen_zur_anzahl(neu, server, anzahl):
    haller = neu(server + "#funk-kristall")  # N08: Anas Nachrichten im Klartext nur bis 12
    brandt = neu(server + "#frost-anker")    # N04: Vahls Funkspruch nur bis 10
    api(server, "POST", {"anzahl": anzahl})
    api(server, "POST", {"argus": True})
    for page in (haller, brandt):
        jetzt_fragen(page)
        page.locator("#toast").wait_for(state="visible")
        page.click("#t-argus")
    assert haller.locator("#server .blk p").inner_text() == besetzung.update_text(8, anzahl)
    assert brandt.locator("#server .blk p").inner_text() == besetzung.update_text(4, anzahl)
    assert ("Hab ihn kurz eingesperrt" in haller.locator("#server").inner_text()) == (anzahl <= 12)


def test_anzahl_aendern_aendert_text(neu, server):
    api(server, "POST", {"anzahl": 12})
    api(server, "POST", {"argus": True})
    haller = neu(server + "#funk-kristall")
    haller.click("#t-argus")
    expect(haller.locator("#server")).to_contain_text("Hab ihn kurz eingesperrt")
    api(server, "POST", {"anzahl": 13})
    jetzt_fragen(haller)
    expect(haller.locator("#server")).to_contain_text("Der Inhalt ist verschlüsselt")
    assert haller.locator("#toast").is_hidden(), "kein zweites „ARGUS ist online“"


def test_zuruecksetzen(neu, server):
    api(server, "POST", {"anzahl": 17})
    api(server, "POST", {"argus": True})
    handy = neu(server + "#nord-lampe")
    handy.locator("#toast").wait_for(state="visible")
    lk = neu(server + "lehrkraft/")
    expect(lk.locator("#lv-reset")).to_be_enabled()
    lk.click("#lv-reset")
    expect(lk.locator("#lv-st")).to_contain_text("noch offline")
    assert Handler.stand["argus"] is False and Handler.stand["anzahl"] is None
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
    assert handy.locator("#server .blk p").inner_text() == besetzung.update_text(7, 17)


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
