"""Steuerpult im Lehrkraft-Bereich: Funkfenster, Nachrichten, Spielende, Ersatzcode.
Der Test-Server bildet /api/stand wie src/worker.js nach (conftest.Handler)."""
import pytest
from playwright.sync_api import expect

from build_page import ERSATZ, SCHLUSS
from conftest import Handler, leer
from data import UPD
from test_live import api, jetzt_fragen, neu  # noqa: F401  (neu ist eine Fixture)


@pytest.fixture(autouse=True)
def neue_runde():
    Handler.stand = leer()
    yield
    Handler.stand = leer()


def lehrkraft(neu, server):
    lk = neu(server + "lehrkraft/")
    expect(lk.locator("#funk-go")).to_be_enabled()
    return lk


def test_funkfenster(neu, server):
    nord, kap = neu(server + "#blau-moewe"), neu(server + "#kamera-fuchs")
    lk = lehrkraft(neu, server)
    assert nord.locator("#lbar").inner_text() == ""
    lk.click("#funk-go")
    expect(lk.locator("#funk-st")).to_contain_text("Funkfenster offen seit")
    expect(lk.locator("#funk-go")).to_have_text("Funkfenster schließen")
    for handy in (nord, kap):
        jetzt_fragen(handy)
        expect(handy.locator("#lbar .funk")).to_contain_text("Funkfenster offen")
        handy.click("#t-plan")  # bleibt in jedem Reiter sichtbar
        expect(handy.locator("#lbar .funk")).to_be_visible()
    lk.click("#funk-go")
    expect(lk.locator("#funk-st")).to_have_text("Funk ist geschlossen.")
    jetzt_fragen(nord)
    expect(nord.locator("#lbar .funk")).to_have_count(0)


def test_nachrichten_kommen_nur_beim_richtigen_an(neu, server):
    brandt = neu(server + "#frost-anker")       # N04, Station Nordlicht
    ruiz = neu(server + "#blau-moewe")          # N03, Station Nordlicht
    mbeki = neu(server + "#kamera-fuchs")       # K17, Kap Frost
    lk = lehrkraft(neu, server)

    def schicke(an, text):
        lk.select_option("#msg-an", an)
        lk.fill("#msg-text", text)
        lk.click("#msg-go")
        expect(lk.locator("#msg-list li").first).to_contain_text(text)
        expect(lk.locator("#msg-text")).to_have_value("")

    schicke("alle", "An alle: Noch zehn Minuten.")
    schicke("4", "Nur für Brandt <b>fett?</b>")
    schicke("kapfrost", "Kap Frost: Funkgerät prüfen.")
    assert lk.locator("#msg-list li").count() == 3
    assert "an N04 · Jonas Brandt" in lk.locator("#msg-list li").nth(1).inner_text()

    erwartet = {brandt: ["Nur für Brandt <b>fett?</b>", "An alle: Noch zehn Minuten."],
                ruiz: ["An alle: Noch zehn Minuten."],
                mbeki: ["Kap Frost: Funkgerät prüfen.", "An alle: Noch zehn Minuten."]}
    for handy, texte in erwartet.items():
        handy.click("#t-plan")
        jetzt_fragen(handy)
        expect(handy.locator("#toast")).to_be_visible()
        assert handy.locator("#toast-t").inner_text() == "Neue Nachricht"
        assert handy.locator("#toast-x").inner_text() == texte[0]
        assert "neu" in handy.locator("#t-rolle").get_attribute("class")
        handy.click("#toast button")
        expect(handy.locator("#msgs li p")).to_have_text(texte)  # neueste zuerst
        assert handy.locator("#msgs li.neu").count() == len(texte)
        assert handy.locator("#toast").is_hidden()
        assert "neu" not in handy.locator("#t-rolle").get_attribute("class")
    assert brandt.locator("#msgs b").count() == 0, "Text wird nicht als HTML ausgewertet"
    assert "nur an dich" in brandt.locator("#msgs li").first.inner_text()

    # Löschen verschwindet auch auf dem Handy, ohne neuen Hinweis
    lk.on("dialog", lambda d: d.accept())
    lk.locator("#msg-list li").filter(has_text="Kap Frost").get_by_role("button", name="Löschen").click()
    expect(lk.locator("#msg-list li")).to_have_count(2)
    jetzt_fragen(mbeki)
    expect(mbeki.locator("#msgs li p")).to_have_text(["An alle: Noch zehn Minuten."])
    assert mbeki.locator("#toast").is_hidden()

    # Neu laden: gelesene Nachrichten lösen keinen zweiten Hinweis aus
    ruiz.reload()
    jetzt_fragen(ruiz)
    ruiz.wait_for_timeout(300)
    assert ruiz.locator("#toast").is_hidden()


def test_spielende(neu, server):
    handy = neu(server + "#schnee-kessel")
    handy.click("#t-personen")
    lk = lehrkraft(neu, server)
    lk.click("#ende-go")
    expect(lk.locator("#ende-st")).to_contain_text("Spielende angezeigt seit")
    assert Handler.stand["ende"] is True
    jetzt_fragen(handy)
    expect(handy.locator("#toast")).to_be_visible()
    assert handy.locator("#toast-t").inner_text() == "Spielende"
    expect(handy.locator("#lbar .ende")).to_be_visible()
    handy.click("#lbar .ende")
    expect(handy.locator("#ende p")).to_have_text(SCHLUSS)
    assert handy.locator("#toast").is_hidden()
    # zurücknehmen
    lk.click("#ende-go")
    expect(lk.locator("#ende-st")).to_have_text("Das Spiel läuft.")
    jetzt_fragen(handy)
    expect(handy.locator("#ende")).to_have_count(0)
    expect(handy.locator("#lbar .ende")).to_have_count(0)


def test_alles_zuruecksetzen(neu, server):
    for aktion in ({"argus": "u"}, {"funk": True}, {"ende": True}, {"nachricht": {"an": "alle", "text": "Hallo"}}):
        api(server, "POST", aktion)
    handy = neu(server + "#gletscher-uhr")
    expect(handy.locator("#lbar .funk")).to_be_visible()
    lk = lehrkraft(neu, server)
    expect(lk.locator("#msg-list li")).to_have_count(1)
    lk.click("#lv-reset")
    expect(lk.locator("#lv-st")).to_contain_text("noch offline")
    expect(lk.locator("#msg-list li")).to_have_count(0)
    assert {k: v for k, v in Handler.stand.items() if k != "nr"} == {k: v for k, v in leer().items() if k != "nr"}
    jetzt_fragen(handy)
    expect(handy.locator("#lbar")).to_have_text("")
    handy.click("#t-rolle")
    expect(handy.locator("#msgs")).to_have_count(0)
    expect(handy.locator("#ende")).to_have_count(0)
    handy.click("#t-argus")
    expect(handy.locator("#p-argus")).to_contain_text("ARGUS ist offline")


@pytest.mark.parametrize("code, variante", sorted(ERSATZ.items()))
def test_ersatzcode_ohne_netz(neu, server, code, variante):
    handy = neu(server + "#frost-anker")
    handy.context.set_offline(True)
    handy.click("#t-argus")
    handy.click("#zumcode")
    handy.fill("#c", code.replace("-", " ").upper())
    handy.click("#f button")
    expect(handy.locator("#server .blk p")).to_have_text(UPD[4][variante])
    assert handy.locator("#rolle h2").inner_text() == "Jonas Brandt"
    handy.context.set_offline(False)


def test_ersatzcode_braucht_erst_die_rolle(neu, server):
    handy = neu(server)
    handy.fill("#c", next(iter(ERSATZ)))
    handy.click("#f button")
    expect(handy.locator("#e")).to_contain_text("Öffne zuerst deine Rolle")
    assert handy.locator("#server").count() == 0


def test_lehrkraft_zeigt_ersatzcodes(neu, server):
    lk = lehrkraft(neu, server)
    text = lk.locator("#k-argus .ersatz").inner_text()
    assert all(code in text for code in ERSATZ)


def test_spieluhr_erinnert_an_funkfenster(neu, server):
    lk = lehrkraft(neu, server)
    assert lk.locator("#funk-tip").is_hidden()
    lk.click("#go")  # Spieluhr starten
    for _ in range(20):
        lk.click("#plus")  # vorspulen auf Minute 20: Funkfenster laut Plan
    expect(lk.locator("#funk-tip")).to_contain_text("jetzt ein Funkfenster")
    expect(lk.locator("#funk-go")).to_have_class("btn big puls")
    lk.click("#funk-go")
    expect(lk.locator("#funk-tip")).to_be_hidden()
    lk.click("#plus")  # Minute 21: vorbei
    expect(lk.locator("#funk-tip")).to_contain_text("vorbei")
    lk.click("#funk-go")
    expect(lk.locator("#funk-tip")).to_be_hidden()
