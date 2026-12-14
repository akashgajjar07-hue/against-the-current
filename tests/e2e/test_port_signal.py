"""Flagship site: warehouse, Consequence Engine, K5 journey, dial, graphs, verdict, summary page, disclosures."""
import itertools
import json
import re
from pathlib import Path

import pytest

from conftest import Watch, open_ready

ROOT = Path(__file__).resolve().parents[2]
TEACH = json.loads((ROOT / "site/data/teaching/illustrative_k5.json").read_text())["data"]
FR = json.loads((ROOT / "site/data/model/frontier.json").read_text())["data"]
RB = json.loads((ROOT / "site/data/model/results_base.json").read_text())["data"]
DECIDABLE = ["K1", "K2", "K3", "K4", "K5"]
BASE = TEACH["baseline_no_discretionary_diversion"]
SKUS = ["A_drill", "B_adhes", "C_LED"]


def num(txt):
    return int(re.sub(r"[^\d]", "", txt))


def pick(page, ids):
    for i in ids:
        page.click(f"#twoslot .eng-box[data-id='{i}']")


def shelf_numbers(page, which):
    """On-shelf quantity per product from the written text of the nth warehouse in the run section."""
    wh = page.locator("#twoslot .eng-whs .wh").nth(which)
    return [num(t) for t in wh.locator(".wh-qty").all_inner_texts()]


def test_no_global_mode_switch_remains(page, site_url):
    page.add_init_script("localStorage.setItem('atc-mode','expert')")
    open_ready(page, site_url, details=False)
    assert page.locator(".mode-toggle, .mode-btn, #mode-status, [data-mode]").count() == 0
    assert page.evaluate("document.documentElement.dataset.mode") is None
    assert page.locator("body").evaluate("b => b.className.includes('mode')") is False


def test_disclosures_start_closed_and_deep_links_open_them(page, site_url):
    open_ready(page, site_url, details=False)
    assert page.locator("details.research[open]").count() == 0
    open_ready(page, site_url + "#fig-choke", details=False)
    assert page.locator("#fig-choke").is_visible()
    assert page.locator("#more-signal").get_attribute("open") is not None


def test_day_demo_matches_the_arithmetic(page, site_url):
    open_ready(page, site_url, details=False)
    day = page.locator("#warehouse-day")
    day.scroll_into_view_if_needed()
    facts = day.locator(".day-facts").inner_text()
    assert "10.5 days" in facts and "71 bags" in facts and "day 17" in facts
    page.fill("#day-range", "0")
    page.dispatch_event("#day-range", "input")
    assert [num(t) for t in day.locator(".wh-qty").all_inner_texts()] == [300, 2500, 600]
    page.click("#warehouse-day [data-day='17']")
    q = [num(t) for t in day.locator(".wh-qty").all_inner_texts()]
    assert q[1] == 71 and q[0] == 0 and q[2] == 0
    assert "different calculation" in day.inner_text()  # not confused with the eight-week case


def test_zero_selection_equals_baseline(page, site_url):
    open_ready(page, site_url, details=False)
    assert num(page.locator(".eng-big").inner_text()) == 0
    assert page.locator(".eng-count strong").inner_text() == "2"
    page.fill("#wk-range", "8"); page.dispatch_event("#wk-range", "input")
    assert shelf_numbers(page, 0) == shelf_numbers(page, 1)


@pytest.mark.parametrize("box", DECIDABLE)
def test_single_selection_matches_export(page, site_url, box):
    open_ready(page, site_url, details=False)
    pick(page, [box])
    s = next(x for x in TEACH["singles"] if x["ids"] == [box])
    assert num(page.locator(".eng-big").inner_text()) == s["modelled_cost_avoided"]
    assert page.locator(".eng-count strong").inner_text() == "1"


@pytest.mark.parametrize("pair", list(itertools.combinations(DECIDABLE, 2)), ids="+".join)
def test_all_ten_pairs(page, site_url, pair):
    open_ready(page, site_url, details=False)
    pick(page, pair)
    want = next(p for p in TEACH["pairs"] if tuple(p["ids"]) == pair)["modelled_cost_avoided"]
    assert num(page.locator(".eng-big").inner_text()) == want
    assert page.locator(".eng-count strong").inner_text() == "0"


def test_third_pick_gives_message_and_reset_works(page, site_url):
    open_ready(page, site_url, details=False)
    pick(page, ["K1", "K2", "K3"])
    assert "Both slots are full" in page.locator(".eng-status").inner_text()
    assert page.locator("#twoslot .eng-box[aria-pressed='true']").count() == 2
    page.click("#twoslot >> text=Reset")
    assert page.locator("#twoslot .eng-box[aria-pressed='true']").count() == 0
    assert page.locator(".eng-count strong").inner_text() == "2"
    # K6 and K7 are not choices
    assert page.locator("#twoslot button[data-id='K6'], #twoslot button[data-id='K7']").count() == 0


@pytest.mark.parametrize("pair", list(itertools.combinations(DECIDABLE, 2)), ids="+".join)
def test_refusal_scenarios_match_export(page, site_url, pair):
    open_ready(page, site_url, details=False)
    pick(page, pair)
    entry = next(p for p in TEACH["pairs"] if tuple(p["ids"]) == pair)
    # all accepted is the default
    assert num(page.locator(".eng-big").inner_text()) == entry["modelled_cost_avoided"]
    answers = page.locator(".eng-answer button")
    for r in entry["if_requests_refused"]:
        page.click(f".eng-answer button:text-is('{r['refused_group']} says no')")
        assert num(page.locator(".eng-big").inner_text()) == r["modelled_cost_avoided"], r["refused_group"]
    if answers.count() == 3:  # two ships: "every request refused" is offered and equals the baseline
        page.click(".eng-answer button:text-is('Every request refused')")
        assert num(page.locator(".eng-big").inner_text()) == 0
        page.fill("#wk-range", "8"); page.dispatch_event("#wk-range", "input")
        assert shelf_numbers(page, 0) == shelf_numbers(page, 1)


@pytest.mark.parametrize("week", range(0, 9))
def test_weekly_stock_and_receipts_match_export(page, site_url, week):
    open_ready(page, site_url, details=False)
    pick(page, ["K2", "K5"])
    page.fill("#wk-range", str(week)); page.dispatch_event("#wk-range", "input")
    pair = next(p for p in TEACH["pairs"] if p["ids"] == ["K2", "K5"])
    for which, data in ((0, BASE), (1, pair)):
        wh = page.locator("#twoslot .eng-whs .wh").nth(which)
        for i, s in enumerate(SKUS):
            net = TEACH["assumptions"]["skus"][s]["on_hand"] if week == 0 else data["end_of_week_net_stock"][s][week - 1]
            assert num(wh.locator(".wh-qty").nth(i).inner_text()) == max(net, 0), (which, s, week)
            waiting = wh.locator(".wh-wait").nth(i)
            if net < 0:
                assert num(waiting.inner_text()) == -net and waiting.is_visible()
            else:
                assert not waiting.is_visible()
            got = 0 if week == 0 else data["receipts_by_week"][s][week - 1]
            sub = wh.locator(".wh-sub").nth(i)
            assert (sub.is_visible() and num(sub.inner_text()) == got) if got else not sub.is_visible()


def test_week_controls_keyboard_and_reduced_motion(browser, site_url):
    ctx = browser.new_context(reduced_motion="reduce")
    pg = ctx.new_page()
    open_ready(pg, site_url, details=False)
    pg.focus("#twoslot .eng-box[data-id='K4']")
    pg.keyboard.press("Space")
    assert pg.get_attribute("#twoslot .eng-box[data-id='K4']", "aria-pressed") == "true"
    pg.keyboard.press("Enter")
    assert pg.get_attribute("#twoslot .eng-box[data-id='K4']", "aria-pressed") == "false"
    assert pg.locator(".wk-out").inner_text() == "start"  # week 0 on load
    pg.click("#twoslot >> text=Next week")
    assert "week 1 of 8" in pg.locator(".wk-out").inner_text()
    pg.click("#twoslot >> text=Back")
    assert pg.locator(".wk-out").inner_text() == "start"
    pg.click("#twoslot >> text=Play")
    pg.wait_for_function("document.querySelector('.wk-out').textContent.includes('week 2')", timeout=4000)
    pg.click("#twoslot >> text=Pause")
    assert pg.evaluate("getComputedStyle(document.querySelector('.tl-chip')).transitionDuration") in ("0s", "0.001s")
    ctx.close()


def test_k5_journey_and_shelf_countdown(page, site_url):
    open_ready(page, site_url, details=False)
    page.click("#k5-next")
    assert "Stage 2" in page.locator(".k5-caption").inner_text()
    page.click("#k5-journey [data-acc='0']")
    page.click("#k5-next"); page.click("#k5-next")
    assert "week 6" in page.locator(".k5-caption").inner_text()
    page.click("#k5-journey [data-acc='1']")
    if not page.eval_on_selector("#k5-weeks", "e => e.open"):
        page.click("#k5-weeks > summary")
    page.click("#shelf-countdown [data-w='8']")
    k5 = next(s for s in TEACH["singles"] if s["ids"] == ["K5"])
    wh = page.locator("#shelf-countdown .wh").nth(1)
    for i, s in enumerate(SKUS):
        assert num(wh.locator(".wh-qty").nth(i).inner_text()) == max(k5["end_of_week_net_stock"][s][7], 0)
    t = page.locator("#shelf-countdown").inner_text().lower()
    assert "k5 diverted" in t and "k5 waits" in t


def test_dial_default_and_all_44_points(page, site_url):
    open_ready(page, site_url, details=False)
    out = page.locator("#dial .dial-out").inner_text()
    assert "88,310" in out and "85,500" in out and "2,809" in out
    for cid, model in itertools.product("AB", ("independent", "correlated")):
        page.click(f"#dial .chart-controls button >> nth={0 if cid == 'A' else 1}")
        page.click(f"#dial button:text-is('{'Independent refusals' if model == 'independent' else 'Same-ship refusals'}')")
        pts = FR["cases"][cid]["models"][model]["points"]
        assert page.locator("#dial .dial-btns button").count() == 11  # only the eleven tested rates exist
        for i, p in enumerate(pts):
            page.click(f"#dial .dial-btns button[data-i='{i}']")
            t = page.locator("#dial .dial-out").inner_text().lower()
            assert f"{p['eval']['P5r']['mean']:,}" in t and f"{p['eval'][p['best_heuristic']]['mean']:,}" in t, (cid, model, p["q"])


def test_cheaper_is_not_safer_graph_uses_the_data(page, site_url):
    open_ready(page, site_url, details=False)
    p = RB["cases"]["B"]["policies"]
    assert p["P2"]["mean"] - p["P5"]["mean"] == 10471 and p["P5"]["cvar95"] - p["P2"]["cvar95"] == 22058
    t = page.locator("#safer").inner_text().replace(",", "")
    for v in (p["P2"]["mean"], p["P5"]["mean"], p["P2"]["cvar95"], p["P5"]["cvar95"], 10471, 22058):
        assert str(v) in t, v
    assert "Cheaper doesn't always mean safer" in t.replace("’", "'")


def test_compare_values_match_exports(page, site_url):
    open_ready(page, site_url, details=False)
    t = page.locator("#compare .cmp-grid").inner_text().replace(",", "")
    for pid in ("P2", "P5"):
        assert str(RB["cases"]["B"]["policies"][pid]["mean"]) in t
    page.select_option("#cmp-b", "P0")
    assert str(RB["cases"]["B"]["policies"]["P0"]["cvar95"]) in page.locator("#compare .cmp-grid").inner_text().replace(",", "")


def test_emergency_and_verdict(page, site_url):
    open_ready(page, site_url, details=False)
    assert "266 units" in page.locator("#emergency").inner_text()
    v = page.locator("#verdict").inner_text()
    assert "0 of 16" in v and "of 8" in v


def test_research_wording_guards(page, site_url):
    open_ready(page, site_url, details=False)
    body = page.locator("body").inner_text()
    low = body.lower()
    assert "about 6%" not in low and "safest" not in low and "16.2%" not in body.split("Superseded")[0]
    assert "normal range" not in low.replace('no unsupported "normal range"', "")
    # jargon stays inside disclosures: the visible (closed) page never shows these
    visible = page.evaluate("document.body.innerText")
    assert "P5r" not in visible  # "Refusal-aware optimiser" is the agreed plain name


@pytest.mark.parametrize("width", [1440, 390])
def test_axe_and_overflow(page, site_url, width):
    page.set_viewport_size({"width": width, "height": 900})
    watch = open_ready(page, site_url)
    assert page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth") <= 0
    page.add_script_tag(path=str(ROOT / "tests/e2e/vendor/axe.min.js"))
    res = page.evaluate("axe.run(document, {runOnly: ['wcag2a','wcag2aa']}).then(r => r.violations.filter(v => ['serious','critical'].includes(v.impact)).map(v => ({id: v.id, n: v.nodes.length, t: v.nodes[0].target})))")
    assert res == [], res
    assert watch.problems == []


def test_summary_page(page, site_url):
    watch = Watch(page)
    page.goto(site_url + "summary/")
    body = page.locator("body").inner_text()
    for must in ["64,208", "60,228", "0 of 16", "61 days", "not cash", "10,471", "22,058", "3,980"]:
        assert must in body, must
    assert "16.2" not in body
    assert "port-signal/hero-" in page.locator("img.model").evaluate("i => i.currentSrc")
    assert page.locator("a[href='../#two-slots']").count() >= 1
    assert watch.problems == []


@pytest.mark.parametrize("width,height", [(1440, 900), (390, 844)])
def test_playback_fits_one_screen_and_restarts_at_week_zero(page, site_url, width, height):
    page.set_viewport_size({"width": width, "height": height})
    open_ready(page, site_url, details=False)
    pick(page, ["K2", "K5"])
    page.click("#twoslot >> text=Play")
    page.wait_for_function("+document.querySelector('#wk-range').value >= 2", timeout=8000)
    page.click("#twoslot >> text=Pause")
    page.wait_for_timeout(900)
    r = page.evaluate("(() => { const b = document.querySelector('.playback').getBoundingClientRect(); return [b.top, b.bottom, b.height, document.querySelector('.masthead').getBoundingClientRect().bottom]; })()")
    assert r[2] <= 760 and r[0] >= r[3] - 2 and r[1] <= height, r
    shown = page.locator("#twoslot .eng-whs .wh:visible")
    assert shown.count() == (2 if width > 700 else 1)
    if width <= 700:
        assert "Your plan" == shown.get_attribute("aria-label")
        page.click(".plan-toggle button[data-plan='base']")
        assert shown.get_attribute("aria-label") == "Original plan"
    page.click("#twoslot .eng-box[data-id='K2']")  # any change of choice goes back to week 0
    assert page.locator(".wk-out").inner_text() == "start"


def test_timeline_chip_labels_stay_readable_in_every_state(page, site_url):
    """Every box label must keep AA contrast at every week: original, diverted, refused and fixed."""
    open_ready(page, site_url, details=False)
    ratios = """() => [...document.querySelectorAll('#twoslot .tl-chip')].map((c) => {
      const lum = (v) => v.match(/[\\d.]+/g).slice(0, 3).map((x) => { x /= 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; })
        .reduce((t, x, i) => t + x * [0.2126, 0.7152, 0.0722][i], 0);
      const s = getComputedStyle(c), [a, b] = [lum(s.color), lum(s.backgroundColor)];
      return [c.dataset.id, c.textContent, (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05)];
    })"""
    def check():
        for week in (0, 3, 6, 8):
            page.eval_on_selector("#wk-range", "(e, w) => { e.value = w; e.dispatchEvent(new Event('input')); }", week)
            page.wait_for_timeout(400)  # background-colour transition
            for cid, text, ratio in page.evaluate(ratios):
                assert text.strip() == cid and ratio >= 4.5, (week, cid, text, ratio)
    check()
    pick(page, ["K2", "K5"])
    check()
    page.click("#twoslot .eng-answer button:has-text('says no')")
    check()
