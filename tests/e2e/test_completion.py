"""Completion-run checks: arrival bars, cost-versus-risk selector, demo playback, light surfaces, wording, widths."""
import json
import re
from pathlib import Path

import pytest

from conftest import open_ready

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "site" / "data"
CASES = json.loads((DATA / "model" / "cases.json").read_text())["data"]
RB = json.loads((DATA / "model" / "results_base.json").read_text())["data"]["cases"]["B"]["policies"]


def test_arrival_bars_sit_on_their_week_and_match_data(page, site_url):
    open_ready(page, site_url, details=False)
    lo, x0, cw = (float(page.get_attribute("#arrival-dist .arr-now", f"data-{k}")) for k in ("lo", "x0", "cw"))
    bars = page.eval_on_selector_all("#arrival-dist .arr-bar", """els => els.map(e => ({route: e.dataset.route,
        week: +e.dataset.week, p: +e.dataset.p, x: +e.getAttribute('x'), w: +e.getAttribute('width')}))""")
    dist = CASES["cases"]["B"]["distributions"] if "cases" in CASES else CASES["B"]["distributions"]
    assert len(bars) == sum(len(dist[r]) for r in ("WAIT", "KF", "AIR"))
    for b in bars:
        assert abs(b["x"] + b["w"] / 2 - (x0 + (b["week"] - lo + 0.5) * cw)) < 0.01
        assert b["p"] == next(d["p"] for d in dist[b["route"]] if d["week"] == b["week"])
    page.click("#k5-weeks > summary")
    page.click("#shelf-countdown [data-w='5']")
    assert page.get_attribute("#arrival-dist .arr-now", "data-week") == "5"


def test_cost_versus_risk_any_two_strategies(page, site_url):
    open_ready(page, site_url, details=False)
    page.select_option("#sf-b", "P6")
    text = page.locator("#safer-chart").inner_text().replace(",", "")
    for v in (RB["P6"]["mean"], RB["P6"]["cvar95"], abs(RB["P6"]["cvar95"] - RB["P2"]["cvar95"])):
        assert str(v) in text


def test_demo_play_and_reset(page, site_url):
    open_ready(page, site_url, details=False)
    page.click("#day-play")
    page.wait_for_function("+document.querySelector('#day-range').value >= 1")
    page.click("#day-reset")
    assert page.input_value("#day-range") == "0" and page.inner_text("#day-play") == "Play"


def test_no_forbidden_wording_in_site_sources():
    files = [p for p in (ROOT / "site").rglob("*") if p.suffix in (".html", ".js", ".css") and "vendor" not in p.parts]
    for p in files:
        low = p.read_text().lower()
        assert not re.search(r"bad-week|bad week|simple/expert|expert-only", low), p
        assert not re.search(r"\bsavings\b", low.replace("not realised savings", "")), p


@pytest.mark.parametrize("path", ["", "summary/"])
def test_no_dark_section_backgrounds(page, site_url, path):
    page.goto(site_url + path)
    page.wait_for_load_state("networkidle")
    dark = page.evaluate("""() => [...document.querySelectorAll('body, header, footer, section, aside, figure, details, div')]
        .filter(e => e.offsetWidth > 250 && e.offsetHeight > 60).map(e => [e.className, getComputedStyle(e).backgroundColor])
        .filter(([, c]) => { const m = c.match(/[\\d.]+/g).map(Number); if (m.length > 3 && m[3] < 0.5) return false;
            return 0.2126 * m[0] + 0.7152 * m[1] + 0.0722 * m[2] < 140; })""")
    assert dark == []


@pytest.mark.parametrize("width,height", [(1440, 900), (1280, 800), (768, 1024), (390, 844), (360, 800)])
@pytest.mark.parametrize("path", ["", "summary/"])
def test_no_horizontal_overflow(page, site_url, path, width, height):
    page.set_viewport_size({"width": width, "height": height})
    page.goto(site_url + path)
    page.wait_for_load_state("networkidle")
    page.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
    page.wait_for_timeout(400)
    assert page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth") <= 0


def test_refused_journey_shows_waiting_art(page, site_url):
    open_ready(page, site_url, details=False)
    page.click("#k5-journey [data-acc='0']")
    srcs = page.eval_on_selector_all("#k5-journey .k5-stage img", "els => els.map(e => e.getAttribute('src').slice(-15))")
    assert srcs[1:4] == ["journey-01.webp"] * 3
    page.click("#k5-journey [data-acc='1']")
    assert page.locator("#k5-journey .k5-stage img").nth(1).get_attribute("src").endswith("journey-02.webp")
