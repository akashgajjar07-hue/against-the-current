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
    open_ready(page, site_url + "#03", details=False)  # opening disclosures above the target afterwards would move it (WebKit has no scroll anchoring)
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
    name = {"A": "Check scenario", "B": "Main scenario"}[case]  # plain names in chapters 00-03
    assert all(name in l for l in labels)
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


BOUND = ["hormuz-date", "alert-rule", "sha", "S", "opt-seed", "N", "eval-seed", "materiality", "acc-fail", "lag", "adv-p2", "adv-p2plus"]


def test_no_placeholders_after_js(page, site_url):
    open_ready(page, site_url)
    for name in BOUND:
        for t in page.locator(f"[data-bind='{name}']").all_inner_texts():
            assert t.strip() and t.strip() != "—", (name, t)
    assert page.locator("#load-status").inner_text() != "Loading data…"
    for sel in ["#finding-text", "#kpi-00", "#timeline", "#hormuz-note", "#claim-history"]:
        txt = page.locator(sel).inner_text()
        assert txt.strip() and "—" not in txt.split()[:1], sel
    empty = page.evaluate("[...document.querySelectorAll('h1,h2,h3,h4')].filter(h => !h.textContent.trim()).length")
    assert empty == 0
    body = page.locator("body").inner_text()
    for bad in ["Against the CurrentProject", "UAECargo", "Loading data…"]:
        assert bad not in body, bad


def test_hormuz_note_reads_both_numbers_from_data(page, site_url):
    open_ready(page, site_url)
    ev = json.loads((ROOT / "site/data/evidence/events.json").read_text())["data"]["events"]
    uk = next(e for e in ev if e["id"] == "ukmto-transits-week-18-nov")["figure"]
    note = page.locator("#hormuz-note").inner_text()
    assert f"{uk['value']} {uk['unit']}" in note
    assert "dark" in note.lower() and "direction and timing" in note


def test_khor_fakkan_flagged_low_coverage(page, site_url):
    open_ready(page, site_url)
    kf = page.locator("#port-multiples .multiple", has=page.locator("h4 > span", has_text="Khor Fakkan"))
    assert "Low AIS coverage" in kf.inner_text()


def test_sixteen_percent_never_headline(page, site_url):
    open_ready(page, site_url)
    assert "16" not in page.locator("#finding-text").inner_text().replace("16 of 16", "")
    assert "superseded" in page.locator("#claim-history").inner_text()


def test_static_html_is_readable_without_js():
    html = (ROOT / "site/index.html").read_text()
    assert "<noscript>" in html
    assert ">—<" not in html
    assert "28 February 2026" in html


IMF_ATTR = "Source: International Monetary Fund, PortWatch, https://portwatch.imf.org (AIS data via the UN Global Platform)"
IMF_TRANSFORM = ("Material transformation: 7-day trailing means, robust z-scores against a fixed 2019–2022 baseline, "
                 "and change-point detection computed by the author; raw daily values are unaltered.")


def test_imf_attribution_and_transformation(page, site_url):
    open_ready(page, site_url)
    for sel in ["#choke-source", "#port-source", "#hormuz-note", "#datasets", ".site-footer"]:
        assert IMF_ATTR in page.locator(sel).inner_text(), sel
    for sel in ["#choke-source", "#detection-transform", "#kpi-00", "#datasets"]:
        assert IMF_TRANSFORM in page.locator(sel).inner_text(), sel
