"""Port Signal redesign: Simple layer, two-slot exercise, K5 journey, dial, comparison, verdict, summary page."""
import itertools
import json
import re
from pathlib import Path

import pytest

from conftest import open_ready

ROOT = Path(__file__).resolve().parents[2]
TEACH = json.loads((ROOT / "site/data/teaching/illustrative_k5.json").read_text())["data"]
FR = json.loads((ROOT / "site/data/model/frontier.json").read_text())["data"]
RB = json.loads((ROOT / "site/data/model/results_base.json").read_text())["data"]
DECIDABLE = ["K1", "K2", "K3", "K4", "K5"]


def num(txt):
    return int(re.sub(r"[^\d]", "", txt))


def pick(page, ids):
    page.click("#two-slots", position={"x": 2, "y": 2})
    for i in ids:
        page.click(f"#twoslot .ts-card[data-id='{i}']")


def test_simple_is_default_and_hides_expert(page, site_url):
    open_ready(page, site_url, mode=None)
    assert page.evaluate("document.documentElement.dataset.mode") == "simple"
    assert not page.locator("#fig-choke").is_visible()
    assert page.locator("#bigchart svg").is_visible()
    page.click(".mode-btn[data-mode='expert']")
    assert page.locator("#fig-choke").is_visible()
    page.click(".mode-btn[data-mode='simple']")
    assert not page.locator("#fig-choke").is_visible()


def test_expert_deep_link_switches_mode(page, site_url):
    open_ready(page, site_url + "#fig-choke", mode=None)
    assert page.evaluate("document.documentElement.dataset.mode") == "expert"


@pytest.mark.parametrize("pair", list(itertools.combinations(DECIDABLE, 2)), ids="+".join)
def test_all_ten_pairs(page, site_url, pair):
    open_ready(page, site_url, mode=None)
    pick(page, pair)
    want = next(p for p in TEACH["pairs"] if tuple(p["ids"]) == pair)["modelled_cost_avoided"]
    assert num(page.locator(".ts-big .t-mono").inner_text()) == want
    assert page.locator("#ts-left").inner_text() == "0"


def test_third_pick_gives_message_and_reset_works(page, site_url):
    open_ready(page, site_url, mode=None)
    pick(page, ["K1", "K2", "K3"])
    assert "Both slots are full" in page.locator(".ts-status").inner_text()
    assert page.locator("#twoslot .ts-card[aria-pressed='true']").count() == 2
    page.click("#twoslot >> text=Reset")
    assert page.locator("#twoslot .ts-card[aria-pressed='true']").count() == 0
    assert page.locator("#ts-left").inner_text() == "2"
    # locked boxes are not buttons
    assert page.locator("#twoslot button.ts-card[data-id='K6'], #twoslot button.ts-card[data-id='K7']").count() == 0


def test_vessel_twist_and_best_pair_credit(page, site_url):
    open_ready(page, site_url, mode=None)
    pick(page, ["K1", "K5"])
    assert "Same ship" in page.locator(".ts-twist h4").inner_text()
    page.click("text=What if the carrier says no?")
    assert "0 AED avoided" in page.locator(".ts-what-if").inner_text()
    page.click("#twoslot .ts-card[data-id='K1']")
    page.click("#twoslot .ts-card[data-id='K2']")  # K5 + K2
    assert "Different ships" in page.locator(".ts-twist h4").inner_text()
    body = page.locator(".ts-compare").inner_text()
    assert "Stronger rule" in body and "60,228" in body and "64,208" in body and "not something only an optimiser can do" in body


def test_k5_journey_and_shelf_countdown(page, site_url):
    open_ready(page, site_url, mode=None)
    page.click("#k5-next")
    assert "Stage 2" in page.locator(".k5-caption").inner_text()
    page.click("#k5-journey [data-acc='0']")
    page.click("#k5-next"); page.click("#k5-next")
    assert "week 6" in page.locator(".k5-caption").inner_text()
    page.click("#k5-journey [data-acc='1']")
    page.click("#shelf-countdown [data-w='8']")
    k5 = next(s for s in TEACH["singles"] if s["ids"] == ["K5"])
    txt = page.locator(".shelf-grid").inner_text()
    assert f"{abs(k5['end_of_week_net_stock']['B_adhes'][7]):,} waiting" in txt  # adhesive week 8 unchanged
    assert "k5 diverted" in txt.lower() and "k5 waits" in txt.lower()


def test_dial_default_and_all_44_points(page, site_url):
    open_ready(page, site_url, mode=None)
    out = page.locator("#dial .dial-out").inner_text().lower()
    assert "meaningful modelled cost advantage" in out.lower() and "88,310" in out and "85,500" in out and "−2,809" in out
    for cid, model in itertools.product("AB", ("independent", "correlated")):
        page.click(f"#dial .chart-controls button >> nth={0 if cid == 'A' else 1}")
        page.click(f"#dial button:text-is('{'Independent refusals' if model == 'independent' else 'Same-ship refusals'}')")
        pts = FR["cases"][cid]["models"][model]["points"]
        assert page.locator("#dial .dial-btns button").count() == 11
        for i, p in enumerate(pts):
            page.click(f"#dial .dial-btns button[data-i='{i}']")
            t = page.locator("#dial .dial-out").inner_text().lower()
            want = {"optimiser_material": "Meaningful modelled cost advantage", "no_material_difference": "No meaningful difference established", "heuristic_better": "The rule is meaningfully cheaper"}[p["label"]]
            assert want.lower() in t, (cid, model, p["q"])
            assert f"{p['eval']['P5r']['mean']:,}" in t and f"{p['eval'][p['best_heuristic']]['mean']:,}" in t


def test_compare_values_match_exports(page, site_url):
    open_ready(page, site_url, mode=None)
    t = page.locator("#compare .cmp-grid").inner_text().replace(",", "")
    for pid in ("P2", "P5"):
        assert str(RB["cases"]["B"]["policies"][pid]["mean"]) in t
    page.select_option("#cmp-b", "P0")  # P0 available, not silently dropped
    assert str(RB["cases"]["B"]["policies"]["P0"]["cvar95"]) in page.locator("#compare .cmp-grid").inner_text().replace(",", "")
    assert "q = 0" in page.locator("#compare .ts-scope").inner_text()


def test_emergency_and_verdict(page, site_url):
    open_ready(page, site_url, mode=None)
    e = page.locator("#emergency").inner_text()
    assert "266 units" in e and "0 units" in e
    v = page.locator("#verdict").inner_text()
    assert "0 of 16" in v and "of 8" in v


def test_no_cvar_bad_week_wording_in_simple(page, site_url):
    open_ready(page, site_url, mode=None)
    body = page.locator("body").inner_text().lower()
    assert "bad-week" not in body and "bad week" not in body
    assert "safest" not in body


@pytest.mark.parametrize("width", [1440, 390])
def test_simple_axe_and_overflow(page, site_url, width):
    page.set_viewport_size({"width": width, "height": 900})
    watch = open_ready(page, site_url, mode=None)
    assert page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth") <= 0
    page.add_script_tag(path=str(ROOT / "tests/e2e/vendor/axe.min.js"))
    res = page.evaluate("axe.run(document, {runOnly: ['wcag2a','wcag2aa']}).then(r => r.violations.filter(v => ['serious','critical'].includes(v.impact)).map(v => ({id: v.id, n: v.nodes.length, t: v.nodes[0].target})))")
    assert res == [], res
    assert watch.problems == []


def test_summary_page(page, site_url):
    watch = open_ready(page, site_url + "summary/", mode=None) if False else None
    page.goto(site_url + "summary/")
    body = page.locator("body").inner_text()
    for must in ["64,208", "60,228", "0 of 16", "61 days", "not cash"]:
        assert must in body, must
    assert "16.2" not in body
    assert page.locator("a[href='../#two-slots']").count() >= 1
