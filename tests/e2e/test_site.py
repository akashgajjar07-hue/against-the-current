"""Browser tests for site/ (Playwright + axe-core). Run: uv run pytest tests/e2e"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from conftest import ROOT, open_ready

AXE = Path(__file__).parent / "vendor" / "axe.min.js"
CHAPTERS = ["00", "01", "02", "03", "04"]


def test_no_console_errors_and_all_chapters_render(page, site_url):
    watch = open_ready(page, site_url)
    for ch in CHAPTERS:
        sec = page.locator(f"section[id='{ch}']")
        assert sec.is_visible(), ch
        assert sec.locator("h1, h2").first.inner_text().strip(), ch
    assert page.locator("#choke-multiples svg").count() == 4
    assert page.locator("#port-multiples svg").count() == 4
    assert page.locator("#map svg").count() == 2
    assert page.locator("#domino-hit [role=tab]").count() == 10
    assert page.locator("#inventory-multiples svg").count() == 3
    assert page.locator("#scatter svg").count() == 1
    assert page.locator("#timeline tbody tr").count() > 10
    assert "PortWatch" in page.locator("#freshness").inner_text()
    assert watch.problems == []


def test_title_and_no_api_keys(page, site_url):
    open_ready(page, site_url)
    assert page.title().startswith("Against the Current")
    html = page.content()
    assert "sk-ant-" not in html


def test_deep_link_03(page, site_url):
    page.set_viewport_size({"width": 1440, "height": 900})
    open_ready(page, site_url + "#03")
    top = page.evaluate("document.getElementById('03').getBoundingClientRect().top")
    assert -5 <= top <= 120, top
    assert page.locator(".chapter-nav a[data-ch='03']").get_attribute("aria-current") == "page"


@pytest.mark.parametrize("case", ["A", "B"])
def test_frontier_both_models_and_cases(page, site_url, case):
    open_ready(page, site_url)
    page.click(f"#fig-frontier button[data-case='{case}']")
    panels = page.locator("#frontier .frontier-panel")
    assert panels.count() == 2
    labels = [panels.nth(i).get_attribute("aria-label") for i in range(2)]
    assert any(l.startswith("Independent") for l in labels) and any(l.startswith("Correlated") for l in labels)
    assert all(f"Case {case}" in l for l in labels)
    # values come from frontier.json: the table has one row per (model, q)
    fr = json.loads((ROOT / "site/data/model/frontier.json").read_text())["data"]
    n = sum(len(m["points"]) for m in fr["cases"][case]["models"].values())
    assert page.locator("#frontier-table tbody tr").count() == n
    # keyboard stepping updates the live readout
    panels.first.focus()
    before = page.locator("#frontier-readout").inner_text()
    page.keyboard.press("ArrowRight")
    assert page.locator("#frontier-readout").inner_text() != before


def test_acceptance_matrix_shows_fail(page, site_url):
    open_ready(page, site_url)
    acc = json.loads((ROOT / "site/data/model/acceptance.json").read_text())["data"]
    cells = [p[v]["passed"] for c in acc["cases"].values() for p in c["primary"].values() for v in ("v1", "v2")]
    verdicts = page.locator("#acceptance td.verdict .fail")
    assert verdicts.count() == sum(1 for x in cells if not x)
    assert "fail" in page.locator("#acceptance-summary").inner_text().lower()


def test_drawer_opens_traps_and_closes(page, site_url):
    open_ready(page, site_url)
    page.click("#domino-hit [role=tab] >> nth=3")
    btn = page.locator("#stage-panel button", has_text="Open assumptions")
    btn.click()
    assert page.locator("#drawer").is_visible()
    page.keyboard.press("Escape")
    assert page.locator("#drawer").is_hidden()
    assert page.evaluate("document.activeElement.textContent").startswith("Open assumptions")


def test_axe_no_serious_or_critical(page, site_url):
    open_ready(page, site_url)
    page.add_script_tag(path=str(AXE))
    res = page.evaluate("async () => (await axe.run(document, {resultTypes: ['violations']})).violations"
                        ".map(v => ({id: v.id, impact: v.impact, n: v.nodes.length, target: v.nodes[0].target}))")
    bad = [v for v in res if v["impact"] in ("serious", "critical")]
    assert bad == [], bad


def test_mobile_390_no_horizontal_overflow(page, site_url):
    page.set_viewport_size({"width": 390, "height": 844})
    watch = open_ready(page, site_url)
    over = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert over <= 0, over
    assert watch.problems == []


def test_no_data_path_shows_no_numbers(page, nodata_url):
    watch = open_ready(page, nodata_url)
    assert page.locator("#choke-multiples .no-data").is_visible()
    assert page.locator("#port-multiples .no-data").is_visible()
    assert page.locator("#choke-multiples path").count() == 0  # no PortWatch lines drawn
    assert page.locator("#kpi-00 .no-data").is_visible()
    assert page.locator("#stage-panel .no-data").is_visible()  # domino stage 1 reads signal data
    # model chapters still render
    assert page.locator("#frontier .frontier-panel").count() == 2
    assert watch.problems == []
