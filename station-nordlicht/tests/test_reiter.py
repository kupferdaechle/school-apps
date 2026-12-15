"""Spielseite mit Reitern: Lage, Rolle, Plan (Räume antippbar), Personen, ARGUS."""
import pytest

import besetzung
from data import ARGUS, ROLES
from orte import ABEND_ORTE, ARGUS_ORTE, RAEUME

PLAN = {"Nordlicht": "nordlicht", "Kap Frost": "kapfrost"}


@pytest.fixture()
def page(browser, server):
    context = browser.new_context(reduced_motion="reduce")  # kein weiches Scrollen zwischen zwei Tipps
    p = context.new_page()
    fehler = []
    p.on("pageerror", lambda e: fehler.append(str(e)))
    p.on("console", lambda m: m.type == "error" and fehler.append(m.text))
    p.fehler = fehler
    yield p
    assert fehler == [], f"Fehler in der Konsole: {fehler}"
    context.close()


def aktiver_reiter(page):
    return page.locator('.tabs [aria-selected="true"]').get_attribute("data-tab")


def tippe_raum(page, rid):
    """Tippt einen Raum im gerade sichtbaren Plan an (dort, wo ein Mensch tippen würde)."""
    page.locator(f'.planbox:not([hidden]) [data-raum="{rid}"]').click(force=True)
    name = page.locator("#raum h3").inner_text()
    assert name == RAEUME[rid]["name"], f"Tipp auf {rid} hat {name!r} gewählt"
    return name


def test_ohne_rolle_startet_mit_lage(page, server):
    page.goto(server)
    assert aktiver_reiter(page) == "lage"
    assert page.locator("#c").is_visible()
    page.click("#t-rolle")
    assert "Noch keine Rolle" in page.locator("#p-rolle").inner_text()
    page.click("#zumcode")
    assert aktiver_reiter(page) == "lage"
    assert page.evaluate("document.activeElement.id") == "c"
    page.click("#t-argus")
    assert "ARGUS ist offline" in page.locator("#p-argus").inner_text()
    assert page.locator("#server").count() == 0


def test_rollencode_oeffnet_reiter_rolle_und_server_code_reiter_argus(page, server):
    page.goto(server + "#frost-anker")
    assert aktiver_reiter(page) == "rolle"
    assert page.locator("#rolle h2").inner_text() == "Jonas Brandt"
    page.goto(server + "#argus-frost-anker")
    assert aktiver_reiter(page) == "argus"
    assert page.locator("#server .blk p").inner_text() == besetzung.update_text(4, 10)


def test_neu_laden_bleibt_im_reiter(page, server):
    page.goto(server + "#sturm-falke")
    page.click("#t-personen")
    page.reload()
    assert aktiver_reiter(page) == "personen"
    assert page.locator("#rolle h2").inner_text() == "Dr. Maren Okafor"


def test_personenverzeichnis(page, server):
    page.goto(server + "#robbe-licht")
    page.click("#t-personen")
    karten = page.locator("#ppl .pc")
    assert karten.count() == len(ROLES)
    for i, r in enumerate(ROLES):
        k = karten.nth(i)
        assert k.locator("h4").inner_text().startswith(r["name"])
        assert k.locator(".job").inner_text() == r["job"]
        assert r["public"] in k.inner_text()
    assert page.locator("#ppl .pc.me h4").inner_text().startswith("Yusuf Demir")
    # Wohnort antippen führt in den Plan
    page.locator('#ppl .pc[data-person="13"] .chip').click()
    assert aktiver_reiter(page) == "plan"
    assert page.locator("#raum h3").inner_text() == "Wohncontainer 1"


@pytest.mark.parametrize("station", ["Nordlicht", "Kap Frost"])
def test_jeder_raum_ist_antippbar(page, server, station):
    page.goto(server)
    page.click("#t-plan")
    page.click(f"#sw-{PLAN[station]}")
    for rid, raum in RAEUME.items():
        if raum["station"] == station:
            assert tippe_raum(page, rid) == raum["name"], rid
            for info in raum["info"]:
                assert info in page.locator("#raum").inner_text(), rid


def test_raum_ohne_rolle_zeigt_bewohner_und_hinweis(page, server):
    page.goto(server)
    page.click("#t-plan")
    tippe_raum(page, "zimmer-dahl")
    text = page.locator("#raum").inner_text()
    assert "Erik Dahl" in text and "Gast" in text
    assert "Mit deiner Rolle siehst du hier auch deine eigenen Zeiten." in text
    assert page.locator(".ov .mk").count() == 0


@pytest.mark.parametrize("rolle", ROLES, ids=lambda r: r["code"])
def test_raum_zeigt_genau_die_eigenen_eintraege(page, server, rolle):
    page.goto(server + "#" + rolle["code"])
    page.click("#t-plan")
    assert page.locator(f"#pl-{PLAN[rolle['station']]}").is_visible(), "Plan der eigenen Station zuerst"
    orte = ABEND_ORTE[rolle["n"]]
    for rid in {rid for o in orte if o for rid in o}:
        tippe_raum(page, rid)
        erwartet = [a[0] for a, o in zip(rolle["abend"], orte) if o and rid in o]
        assert page.locator("#raum .tl b").all_inner_texts() == erwartet, rid
    # Markierungen: eine pro Raum mit eigenen Einträgen, keine ARGUS-Markierung
    assert page.locator(".planbox:not([hidden]) .ov .mk.own").count() == len({rid for o in orte if o for rid in o})
    assert page.locator(".ov .mk.arg").count() == 0


def test_ort_in_der_zeitleiste_fuehrt_zum_raum(page, server):
    page.goto(server + "#blau-moewe")
    page.locator('#rolle .chip[data-go="kuehlkammer"]').click()
    assert aktiver_reiter(page) == "plan"
    assert page.locator("#raum h3").inner_text() == "Kühlkammer"
    assert page.locator("#raum .tl b").all_inner_texts() == ["22:41"]
    assert page.locator(".planbox:not([hidden]) .ov .hl").count() == 1


def test_argus_markierungen_erst_nach_freischaltung(page, server):
    argus_raeume = {rid for o in ARGUS_ORTE for rid in o}
    page.goto(server + "#wind-feder")
    page.click("#t-plan")
    assert page.locator(".ov .mk.arg").count() == 0
    page.goto(server + "#aurora-wind-feder")
    page.click("#t-plan")
    assert page.locator(".planbox:not([hidden]) .ov .mk.arg").count() == len(argus_raeume)
    tippe_raum(page, "buero-vahl")
    erwartet = [a[0] for a, o in zip(ARGUS, ARGUS_ORTE) if "buero-vahl" in o]
    assert page.locator("#raum .log b").all_inner_texts() == erwartet


def test_raum_per_tastatur(page, server):
    page.goto(server)
    page.click("#t-plan")
    page.locator('#pl-nordlicht [data-raum="funkraum"]').focus()
    page.keyboard.press("Enter")
    assert page.locator("#raum h3").inner_text() == "Funkraum"
