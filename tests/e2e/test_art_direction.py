"""Art direction: supplied artwork is used and loads, reference-only art never ships, layout holds at every width."""
import json
import re
from pathlib import Path

import pytest

from conftest import open_ready

ROOT = Path(__file__).resolve().parents[2]
TEACH = json.loads((ROOT / "site/data/teaching/illustrative_k5.json").read_text())["data"]


def num(txt):
    return int(re.sub(r"[^\d]", "", txt))


def load_everything(page):
    page.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i => i.loading = 'eager')")
    page.wait_for_function("[...document.images].every(i => i.complete)", timeout=15000)


def test_supplied_artwork_is_used_and_loads(page, site_url):
    watch = open_ready(page, site_url, details=False)
    hero = page.locator(".ps-hero img")
    assert "port-signal/hero-" in hero.evaluate("i => i.currentSrc")
    assert hero.evaluate("i => i.complete && i.naturalWidth") >= 600
    load_everything(page)
    for name in ("choice-wait", "choice-divert", "choice-air", "journey-01", "journey-03", "journey-05"):
        img = page.locator(f"img[src*='port-signal/{name}']")
        assert img.count() >= 1, name
        assert img.first.evaluate("i => i.naturalWidth") > 0, name
    assert watch.problems == []


def test_reference_only_art_is_never_deployed():
    site = ROOT / "site"
    assert not list(site.rglob("*refusal_frontier*")) and not list(site.rglob("*air_freight_economics*"))
    names = {p.name for p in (site / "assets/img/port-signal").iterdir()}
    assert names <= {f"journey-0{i}.webp" for i in range(1, 6)} | {"choice-wait.webp", "choice-divert.webp", "choice-air.webp", "hero-960.webp", "hero-1600.webp", "manifest.json"}


def test_without_js_the_text_is_readable(browser, site_url):
    ctx = browser.new_context(java_script_enabled=False)
    pg = ctx.new_page()
    pg.goto(site_url)
    assert pg.locator("h1").inner_text().lower().startswith("the ships are delayed")
    assert pg.locator("#warehouse").count() == 1
    ctx.close()


@pytest.mark.parametrize("width", [320, 360, 390, 768, 1024, 1280, 1440])
def test_no_overflow_and_hero_art_leads(page, site_url, width):
    page.set_viewport_size({"width": width, "height": 900})
    watch = open_ready(page, site_url, details=False)
    assert page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth") <= 0
    box = page.locator(".ps-hero img").bounding_box()
    assert box["width"] >= width * (0.5 if width >= 900 else 0.9)  # the artwork is the centrepiece, not a tile
    page.click("#twoslot .eng-box[data-id='K2']")
    page.click("#twoslot .eng-box[data-id='K5']")
    assert num(page.locator(".eng-big").inner_text()) == TEACH["best_pairs"]["modelled_cost_avoided"]
    assert watch.problems == []


@pytest.mark.parametrize("width", [390, 1440])
def test_no_tiny_text_or_clipped_components(page, site_url, width):
    page.set_viewport_size({"width": width, "height": 900})
    open_ready(page, site_url, details=False)
    tiny = page.evaluate("""() => [...document.querySelectorAll('main p, main li, main button, main label, main td')]
        .filter(e => e.offsetParent && e.innerText.trim() && parseFloat(getComputedStyle(e).fontSize) < 10.9).map(e => e.className || e.tagName)""")
    assert tiny == [], tiny[:5]
    clipped = page.evaluate("""() => [...document.querySelectorAll('.wh, .eng-slots, .eng-costs, .tl-wrap')]
        .filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.className)""")
    assert clipped == [], clipped
