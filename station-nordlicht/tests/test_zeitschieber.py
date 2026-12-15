"""Zeitschieber der Auflösung im Lehrkraft-Bereich."""
import pytest
from playwright.sync_api import expect

from laufwege import LAUFWEGE


@pytest.fixture()
def lk(browser, server):
    context = browser.new_context(viewport={"width": 1280, "height": 1000}, reduced_motion="reduce")
    page = context.new_page()
    fehler = []
    page.on("pageerror", lambda e: fehler.append(str(e)))
    page.goto(server + "lehrkraft/#loesung")
    yield page
    assert fehler == []
    context.close()


def stelle(page, minute):
    page.locator("#zs-r").fill(str(minute))  # 0 = 22:20


def punkt(page, person):
    g = page.locator(f'#zs-p-nordlicht .pt[data-p="{person}"]')
    return g


def raum_von(page, person):
    """Raum, in dessen Rechteck der Punkt der Person liegt."""
    return page.evaluate("""p=>{const g=document.querySelector(`#zs-p-nordlicht .pt[data-p="${p}"]`);
      if(!g||g.style.display==='none')return null;
      const m=g.style.transform.match(/translate\\(([-\\d.]+)px, ?([-\\d.]+)px\\)/),x=+m[1],y=+m[2];
      const hit=[...document.querySelectorAll('#zs-p-nordlicht [data-raum]')].filter(e=>{const b=e.getBBox();
        return x>=b.x&&x<=b.x+b.width&&y>=b.y&&y<=b.y+b.height}).map(e=>e.dataset.raum);
      return hit}""", person)


def test_riegel_moment(lk):
    lk.click("#zs-mom button.riegel")
    expect(lk.locator("#zs-uhr")).to_have_text("22:41")
    assert "riegel" in lk.locator("#zs-mom button.riegel").get_attribute("class")
    assert lk.locator("#zs-mom button.riegel").get_attribute("aria-current") == "true"
    expect(lk.locator("#zs-p-nordlicht .zs-riegel")).to_be_visible()
    assert "flur-labor" in raum_von(lk, "3")       # Ana vor der Kühlkammer
    assert "kuehlkammer" in raum_von(lk, "vahl")
    assert "lagerraum" in raum_von(lk, "2")        # Larsen hört das Klack
    expect(lk.locator("#zs-was")).to_contain_text("Ana schiebt den Riegel vor")
    stelle(lk, 20)  # 22:40: Riegel noch offen
    expect(lk.locator("#zs-uhr")).to_have_text("22:40")
    expect(lk.locator("#zs-p-nordlicht .zs-riegel")).to_be_hidden()


@pytest.mark.parametrize("minute", range(0, 51, 5))
def test_jeder_punkt_steht_im_richtigen_raum(lk, minute):
    stelle(lk, minute)
    t = 22 * 60 + 20 + minute
    for person, wege in LAUFWEGE.items():
        pid = str(person)
        nord = person == "vahl" or person <= 10
        w = [w for w in wege if int(w[0][:2]) * 60 + int(w[0][3:]) <= t < int(w[1][:2]) * 60 + int(w[1][3:])]
        if not nord:
            continue
        if not w:
            assert raum_von(lk, pid) is None, (pid, minute)
            continue
        assert w[0][2] in raum_von(lk, pid), (pid, minute, w[0])
        vage = "vage" in punkt(lk, pid).get_attribute("class")
        assert vage == (not w[0][4]), (pid, minute)


def test_liste_und_kap_frost(lk):
    stelle(lk, 5)  # 22:25
    wer = lk.locator("#zs-wer").inner_text()
    assert "Mila Torres: ohne Ortsangabe" in wer
    assert "Jonas Brandt: Hauptflur Wohntrakt (erschlossen)" in wer
    lk.click('[data-zp="kapfrost"]')
    expect(lk.locator("#zs-p-kapfrost")).to_be_visible()
    expect(lk.locator('#zs-p-kapfrost .pt[data-p="17"]')).to_be_visible()   # Mbeki im Funkcontainer
    wer = lk.locator("#zs-wer").inner_text()
    assert "Leon Mbeki: Funkcontainer" in wer and "Jonas Brandt" not in wer


def test_abspielen(lk):
    stelle(lk, 49)
    lk.click("#zs-play")
    expect(lk.locator("#zs-uhr")).to_have_text("23:10", timeout=4000)
    expect(lk.locator("#zs-play")).to_have_text("▶ Abspielen", timeout=4000)
