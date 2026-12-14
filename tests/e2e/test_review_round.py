"""Owner review round: nav, fixed deliveries, spacing, closed disclosures, reworked charts and maps."""
from __future__ import annotations

import itertools
import json

import pytest
from conftest import ROOT, open_ready

SIZES = [(1440, 900), (390, 844)]


def data(path):
    return json.loads((ROOT / "site/data" / path).read_text())["data"]


TEACH, FR, ACC = data("teaching/illustrative_k5.json"), data("model/frontier.json"), data("model/acceptance.json")


@pytest.mark.parametrize("width,height", SIZES)
def test_nav_marks_the_exercise_when_it_is_on_screen(page, site_url, width, height):
    page.set_viewport_size({"width": width, "height": height})
    open_ready(page, site_url, details=False)
    current = "document.querySelector('.chapter-nav a[aria-current=\"page\"]').dataset.ch"
    page.click(".chapter-nav a[data-ch='two-slots']")
    page.wait_for_function(f"{current} === 'two-slots'")
    page.wait_for_timeout(900)  # let smooth scrolling finish
    header = page.eval_on_selector("header.masthead", "e => e.getBoundingClientRect().bottom")
    assert page.eval_on_selector("#two-slots", "e => e.getBoundingClientRect().top") >= header - 2
    page.evaluate("document.getElementById('warehouse').scrollIntoView({behavior: 'instant'})")
    page.wait_for_function(f"{current} === '00'")


def test_fixed_deliveries_match_the_export(page, site_url):
    open_ready(page, site_url, details=False)
    weeks = {a["id"]: a["arrival_week"] for a in TEACH["baseline_no_discretionary_diversion"]["arrivals"]}
    assert page.locator(".fix-card").count() == 2
    for cid in ("K6", "K7"):
        card = page.locator(f"#fix-{cid}")
        assert card.get_attribute("data-week") == str(weeks[cid])
        assert f"arrives week {weeks[cid]}" in card.inner_text()
        row = page.locator(f"#twoslot .tl-row[data-id='{cid}']")
        assert row.inner_text().lower().count("fixed delivery") == 1
        assert f"arrives week {weeks[cid]}" in row.inner_text()
        assert f"planned week {weeks[cid]}" in row.locator(".tl-chip").get_attribute("title")
    assert page.locator(".eng-bays a[href='#fix-K7']").count() == 1
    assert page.locator(".eng-bays .eng-tok:not(.eng-empty)").count() == 0  # K7 is drawn once, on its card


GAPS = """() => {
  const boxes = [];
  for (const e of document.querySelectorAll('main *, footer *')) {
    const content = e.matches('img,svg,input,select,button,table,figure,summary') || [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (!content || e.closest('.sr-only,[hidden]') || !e.checkVisibility()) continue;
    const r = e.getBoundingClientRect(); if (r.height < 2 || r.width < 2) continue;
    boxes.push([r.top + scrollY, r.bottom + scrollY]);
  }
  boxes.sort((a, b) => a[0] - b[0]);
  let end = boxes[0][1], worst = 0;
  for (const [t, b] of boxes) { worst = Math.max(worst, t - end); end = Math.max(end, b); }
  return worst;
}"""


@pytest.mark.parametrize("width,height", SIZES)
def test_no_empty_band_beyond_the_chapter_gap(page, site_url, width, height):
    page.set_viewport_size({"width": width, "height": height})
    open_ready(page, site_url, details=False)
    page.evaluate("document.querySelectorAll('img').forEach(i => i.loading = 'eager')")
    gap = page.evaluate("parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--sp-9')) * 16")
    assert gap == 96
    # the chapter gap plus at most one card's padding (32px) between two pieces of content
    assert page.evaluate(GAPS) <= gap + 32


@pytest.mark.parametrize("width,height", SIZES)
def test_closed_disclosures_take_one_row(page, site_url, width, height):
    page.set_viewport_size({"width": width, "height": height})
    open_ready(page, site_url, details=False)
    hs = page.eval_on_selector_all("details", """els => els.filter(e => !e.open && e.checkVisibility())
        .map(e => [e.querySelector('summary').textContent, e.getBoundingClientRect().height])""")
    assert hs and all(h <= 64 for _, h in hs), [x for x in hs if x[1] > 64]
    assert page.locator("#dial .dial-out details").count() == 1
    assert "Paired difference" not in page.locator("#dial").inner_text()


def test_refusal_chart_all_44_points(page, site_url):
    open_ready(page, site_url, details=False)
    say = page.locator("#dial .dial-say").inner_text()
    assert "3 in 10" in say and "3.2%" in say and "2,809" in say and "a meaningful difference" in say
    for ci, (cid, model) in enumerate(itertools.product("AB", ("independent", "correlated"))):
        page.click(f"#dial .chart-controls button >> nth={0 if cid == 'A' else 1}")
        page.click(f"#dial button:text-is('{'Independent refusals' if model == 'independent' else 'Same-ship refusals'}')")
        pts = FR["cases"][cid]["models"][model]["points"]
        dots = page.eval_on_selector_all("#dial .dot-pt", """els => els.map(e => ({q: +e.dataset.q, est: +e.dataset.est, lo: +e.dataset.lo, hi: +e.dataset.hi,
            cls: e.getAttribute('class'), title: e.querySelector('title').textContent}))""")
        assert len(dots) == len(pts) == 11
        for d, p in zip(dots, pts):
            pd, h = p["paired_P5r_vs_best"], p["eval"][p["best_heuristic"]]["mean"]
            assert d["q"] == p["q"] and p["label"] in d["cls"].split()
            assert d["est"] == pytest.approx(-pd["diff_mean"] / h * 100)
            assert d["lo"] == pytest.approx(-pd["ci_high"] / h * 100) and d["hi"] == pytest.approx(-pd["ci_low"] / h * 100)
            assert d["lo"] <= d["est"] <= d["hi"]
            assert ("No meaningful difference" if p["label"] == "no_material_difference" else "cost advantage" if p["label"] == "optimiser_material" else "rule is meaningfully") in d["title"]
        ticks = page.eval_on_selector_all("#dial .dot-tick[data-tick]", "els => els.map(e => +e.dataset.tick)")
        assert ticks and all(t % 5 == 0 for t in ticks)
        assert "threshold (2%)" in page.locator("#dial .dial-svg").text_content()


def test_verdict_grid_counts(page, site_url):
    open_ready(page, site_url, details=False)
    for test in ("i", "ii", "iii", "iv"):
        cells = page.locator(f"#verdict tr[data-test='{test}'] td[data-case]")
        assert cells.count() == 8
        for k in range(8):
            c = cells.nth(k)
            want = ACC["cases"][c.get_attribute("data-case")]["primary"][c.get_attribute("data-policy")]["v2"][test]["passed"]
            assert c.get_attribute("class") == ("is-pass" if want else "is-fail")
        n = sum(p["v2"][test]["passed"] for case in ACC["cases"].values() for p in case["primary"].values())
        assert page.inner_text(f"#verdict tr[data-test='{test}'] .vg-total") == f"{n} of 8"
    assert "0 of 16 met all four (both protocol versions)" in page.locator("#verdict .verdict-big").inner_text()


def test_activity_callout_lags_and_slope(page, site_url):
    open_ready(page, site_url, details=False)
    call = page.locator("#bigchart .bc-callout").inner_text()
    assert "−96%" in call and "2.7 a day on 22 Nov vs 68.1" in call
    assert page.locator("#bigchart .bc-after").count() == 1
    assert page.eval_on_selector_all("#detect-timeline li", "els => els.map(e => +e.dataset.days)") == [6, 61]
    assert "cheaper on average" in page.locator("#safer .sf-cross-label").text_content()
    assert page.locator("#safer .sf-line").count() == 2
    page.select_option("#sf-b", "P2")
    assert page.locator("#safer .sf-cross-label").count() == 0


OVERLAPS = """() => [...document.querySelectorAll('.map-stage svg')].flatMap(svg => {
  const t = [...svg.querySelectorAll('text, .map-badge circle')].map(e => [e.textContent || 'badge', e.getBoundingClientRect(), e.closest('.map-badge')]);
  const out = [];
  t.forEach(([a, r, g], i) => t.slice(i + 1).forEach(([b, s, h]) => {
    if (g && g === h) return;
    if (Math.min(r.right, s.right) - Math.max(r.left, s.left) > 2 && Math.min(r.bottom, s.bottom) - Math.max(r.top, s.top) > 2) out.push(a + ' / ' + b);
  }));
  return out;
})"""


@pytest.mark.parametrize("width,height", [(1440, 900), (768, 1024), (390, 844), (360, 800)])
def test_maps_labels_routes_and_toggle(page, site_url, width, height):
    page.set_viewport_size({"width": width, "height": height})
    open_ready(page, site_url, details=False)
    assert page.evaluate(OVERLAPS) == []
    assert page.locator("#map-region .map-badge").count() == 4
    assert page.locator("#map-uae [data-leg]").count() == 2
    assert page.locator("#map-uae .map-other").count() == 0 and page.locator("#map-uae [data-place='sohar']").count() == 0
    page.click("#map-uae .map-toggle")
    assert page.locator("#map-uae .map-other").count() > 0 and page.locator("#map-uae [data-place='sohar']").count() == 1
    assert page.evaluate(OVERLAPS) == []
    page.click("#map-uae button[data-view='divert']")
    assert page.locator("#map-uae [data-leg='original-truck']").get_attribute("opacity") == "0.2"
    assert "not for navigation" in page.locator("#map-uae .map-info").inner_text()


@pytest.mark.parametrize("width,height", SIZES)
def test_week_sentence_and_diverted_rows(page, site_url, width, height):
    page.set_viewport_size({"width": width, "height": height})
    open_ready(page, site_url, details=False)
    say = page.locator("#wk-say")
    assert say.inner_text() == "Nothing diverted: K1–K5 wait for the strait and arrive in week 6. K6 and K7 arrive in week 3 regardless."
    assert page.locator("#twoslot .tl-row.is-diverted").count() == 0
    page.click(".eng-box[data-id='K5']")
    assert say.inner_text() == "You diverted K5: it now arrives in week 3 instead of week 6."
    assert page.locator("#twoslot .tl-row.is-diverted").get_attribute("data-id") == "K5"
    page.click("#twoslot .eng-answer button:has-text('says no')")
    assert say.inner_text() == "The carrier said no to K5: it still arrives in week 6."
    assert page.locator("#twoslot .tl-row.is-diverted").count() == 0
    now = page.eval_on_selector("#twoslot .tl-now", "e => [getComputedStyle(e).backgroundColor, getComputedStyle(e).borderTopColor]")
    assert now == ["rgba(0, 124, 131, 0.09)", "rgb(0, 124, 131)"]
