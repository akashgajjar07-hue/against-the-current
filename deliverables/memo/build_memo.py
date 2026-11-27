"""Render the management memo (Markdown + HTML + two-page PDF), the interview guide and the LinkedIn draft.

Every model number is read from site/data/model/*.json and formatted the way engine/RESULTS.md prints it. The build
then checks that every number in the rendered documents also appears in engine/RESULTS.md, and fails otherwise.
The importer (Meridian Gulf Trading LLC, KEZAD) is FICTIONAL: inputs ASSUMED, outputs SIMULATED, not savings.

PDF: rendered from the HTML with Playwright/Chromium (page.pdf), no extra dependency. If Playwright or its browser
is missing, the Markdown and HTML are still written and the PDF step is reported as skipped.

Run:  uv run python deliverables/memo/build_memo.py
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MODEL = REPO / "site" / "data" / "model"
RESULTS_MD = REPO / "engine" / "RESULTS.md"
DOCS = REPO / "deliverables" / "docs"
FONTS = REPO / "site" / "assets" / "fonts"

NUM_RE = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?")
DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
SHA_RE = re.compile(r"\b[0-9a-f]{64}\b")


def load(name):
    with open(MODEL / f"{name}.json", encoding="utf-8") as f:
        return json.load(f)


def number_tokens(text: str) -> list[str]:
    text = SHA_RE.sub(" ", DATE_RE.sub(" ", text))
    text = re.sub(r"(?m)^\s*\d+\. ", " ", text)  # ordered-list markers are not model numbers
    return [t.rstrip(",") for t in NUM_RE.findall(text)]


def results_tokens() -> set[str]:
    text = RESULTS_MD.read_text(encoding="utf-8")
    return {t.rstrip(",") for t in re.findall(r"\d[\d,]*(?:\.\d+)?", text)}


def unmatched_numbers(text: str) -> list[str]:
    ok = results_tokens()
    return sorted({t for t in number_tokens(text) if t not in ok})


def aed(x):
    return f"{abs(int(round(x))):,}"


def pct(x, dp=2):
    return f"{x * 100:.{dp}f}%"


def facts() -> dict:
    res = load("results_base")["data"]["cases"]
    front = load("frontier")["data"]["cases"]
    acc = load("acceptance")["data"]["cases"]
    conv = load("convergence")["data"]["cases"]
    sens = load("sensitivity")["data"]["cases"]
    meta = load("results_base")["meta"]
    A, B = res["A"]["policies"], res["B"]["policies"]
    fa_i = front["A"]["models"]["independent"]
    fa_c = front["A"]["models"]["correlated"]
    fb_i = front["B"]["models"]["independent"]
    fb_c = front["B"]["models"]["correlated"]
    q0 = fa_i["points"][0]
    not_mat_a = [p["q"] for p in fa_i["points"] if p["label"] != "optimiser_material"]
    rel_ac = [p["rel_advantage"] for p in fa_c["points"]]
    rel_bc = [p["rel_advantage"] for p in fb_c["points"]]
    pb3 = next(p for p in fb_i["points"] if abs(p["q"] - 0.3) < 1e-9)
    n_cells = n_fail = 0
    for c in acc.values():
        for pol in c["primary"].values():
            for ver in ("v1", "v2"):
                n_cells += 1
                n_fail += not pol[ver]["passed"]
    bv2 = acc["B"]["primary"]["P5r(0.3,independent)"]["v2"]
    holds = bv2["iv"]["holds"]
    oos_b = [r["oos_mean"] for r in conv["B"]]
    div_b = sorted({r["diverted"] for r in conv["B"]})
    div_a = sorted({r["diverted"] for r in conv["A"]})
    air_a_drill = [v["P5"]["air"].get("A_drill", 0) for v in sens["A"].values()]
    air_a_led = [v["P5"]["air"].get("C_LED", 0) for v in sens["A"].values()]
    return dict(
        sha=meta.get("protocol_sha256", ""),
        p0_det=aed(A["P0"]["deterministic"]["total"]), p4_det=aed(A["P4"]["deterministic"]["total"]),
        p4_mean=aed(A["P4"]["mean"]), p5_mean=aed(A["P5"]["mean"]), p2_mean=aed(A["P2"]["mean"]),
        p2p_mean=aed(A["P2+"]["mean"]),
        p5_vs_p2p=aed(A["P5"]["paired"]["P2+"]["diff_mean"]), p5_vs_p2p_ci=aed(A["P5"]["paired"]["P2+"]["ci95_half"]),
        a_q0_adv=pct(q0["rel_advantage"]),
        a_qstar=f"{fa_i['q_star_grid']:.1f}", a_qstar_i=f"{fa_i['q_star_interp']:.3f}",
        a_notmat=f"{min(not_mat_a):.1f}-{max(not_mat_a):.1f}",
        b_qstar=f"{fb_i['q_star_grid']:.1f}", b_qstar_i=f"{fb_i['q_star_interp']:.3f}",
        a_corr=f"{int(min(rel_ac) * 100)}-{int(max(rel_ac) * 100)}%",
        b_corr=f"{min(rel_bc) * 100:.1f}-{max(rel_bc) * 100:.1f}%",
        n_cells=str(n_cells), n_fail=str(n_fail),
        b3_diff=aed(pb3["paired_P5r_vs_P2"]["diff_mean"]), b3_ci=aed(pb3["paired_P5r_vs_P2"]["ci95_half"]),
        b3_p2=aed(pb3["eval"]["P2"]["mean"]),
        b3_rel=f"{abs(pb3['paired_P5r_vs_P2']['diff_mean']) / pb3['eval']['P2']['mean'] * 100:.1f}%",
        b3_pbetter=f"{pb3['paired_P5r_vs_P2']['p_better'] * 100:.1f}%",
        b3_div=pb3["P5r"]["diverted"], b3_air=str(int(pb3["P5r"]["air"].get("A_drill", 0))),
        bv2_adv=pct(bv2["i"]["rel_adv"]), bv2_ratio=f"{bv2['ii']['ratio']:.3f}",
        bv2_hold=" and ".join(k for k, v in holds.items() if v),
        bv2_nohold=" or ".join(k for k, v in holds.items() if not v),
        oos_b=f"{aed(min(oos_b))}-{aed(max(oos_b))}", div_b=" and ".join(div_b), div_a=" / ".join(div_a),
        air_a_drill=f"{min(air_a_drill)}-{max(air_a_drill)}", air_a_led=f"{min(air_a_led)}-{max(air_a_led)}",
        air_cap="1,200",
        table_a=policy_table(load("policies")["data"]["cases"]["A"], A),
    )


def policy_table(pols: list, res: dict) -> str:
    """Case A base-set table, formatted as engine/RESULTS.md section 2A prints it."""
    from decimal import ROUND_HALF_UP, Decimal  # noqa: PLC0415

    def fill(x):  # RESULTS.md prints fill to 0.1% from the 4-dp export, half-up
        return str((Decimal(str(x)) * 100).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)) + "%"

    rows = ["| Policy | Type | Diverted | Air | Mean | CVaR95 | Fill |",
            "|---|---|---|---|---|---|---|"]
    for p in pols:
        if p["id"] not in ("P0", "P2", "P2+", "P4", "P5", "P6", "P5r(0.3,independent)"):
            continue
        m = res[p["id"]]
        names = {"A_drill": "drill", "C_LED": "LED"}
        air = ", ".join(f"{names[k]} {int(u)}" for k, u in p["air"].items() if u) or "none"
        rows.append(f"| {p['id']} | {p['family']} | {','.join(p['diverted']) or 'none'} | {air} | "
                    f"{aed(m['mean'])} | {aed(m['cvar95'])} | {fill(m['fill'])} |")
    return "\n".join(rows)


BANNER = ("**Provenance.** Meridian Gulf Trading LLC (KEZAD, Abu Dhabi) is a FICTIONAL importer. All its inputs "
          "(containers, stock, costs, capacities, probabilities) are ASSUMED; every result below is SIMULATED. "
          "Differences between policies are simulated cost differences on an invented case, **not savings**.")


def memo_md(f: dict) -> str:
    return f"""# Management memo: responding when the route becomes unreliable

**To:** Head of Supply Chain, Meridian Gulf Trading LLC (fictional) · **Re:** Container response to the Strait of Hormuz disruption · **Status:** draft for review · **Source of every number:** `engine/RESULTS.md` (Protocol v2)

> {BANNER}

## 1. Bottom line

- **With every change-of-destination (COD) request accepted**, the stochastic optimiser (P5) had a mean simulated cost of AED {f['p5_mean']} against AED {f['p2p_mean']} for the better planner rule (P2+), a gap of {f['a_q0_adv']} (AED {f['p5_vs_p2p']} +/- {f['p5_vs_p2p_ci']}). Case A, base set.
- **Once carriers may refuse COD requests, the answer depends on how they refuse.** Independent refusals: no material difference at q = {f['a_notmat']} (q* = {f['a_qstar']} on the grid, {f['a_qstar_i']} interpolated). Vessel-level (correlated) refusals: the optimiser stays materially better at every q (about {f['a_corr']} in Case A, {f['b_corr']} in Case B).
- **No optimiser passed its own test.** All {f['n_cells']} primary cells of the acceptance test registered before any result FAIL ({f['n_fail']} of {f['n_cells']}). We report that as the main result, not a footnote.

## 2. What we found, including what did not work

- **The model reproduces the original case exactly** (fixed routing P0 plan total {f['p0_det']}; deterministic MIP P4 plan total {f['p4_det']}). The planning workbook rebuilds both totals with live formulas.
- **A plan that looks best on planning dates is not best in simulation.** P4 has the lowest plan-date total ({f['p4_det']}) but a simulated mean of {f['p4_mean']}, above P5 at {f['p5_mean']}. Plans should be compared across simulated delays, not on one set of dates.
- **Closest to passing:** Case B P5r(0.3) under v2 passed (i) advantage {f['bv2_adv']}, (ii) CVaR ratio {f['bv2_ratio']} and (iii) fill, but failed (iv) robustness: it holds in {f['bv2_hold']}, not in {f['bv2_nohold']}.
- **Case B, 30% independent refusal:** the refusal-aware plan (diverts {f['b3_div']}, flies {f['b3_air']} drill kits) is cheaper than P2 by AED {f['b3_diff']} +/- {f['b3_ci']} ({f['b3_rel']} of P2's {f['b3_p2']}; cheaper in {f['b3_pbetter']} of scenarios). Small, and not robust.
- **Where the optimiser's edge comes from at high refusal:** buying more drill air freight, up to the whole {f['air_cap']} kg allotment. The fixed rules do not know the refusal rate, so the right-hand side of the frontier overstates the gap against a planner who does. A refusal-aware rule was not tested.
- **Air freight depends on an accounting question.** If air-freighted units are charged at purchase value, optimiser air freight drops to zero or near zero; only when air units fully replace a future purchase order does the plan come back.
- **Stability.** Case A diversion ({f['div_a']}) is stable across penalties and seeds. Case B flips between {f['div_b']} (out-of-sample {f['oos_b']}, a near-tie). Air freight is a range, not a point: Case A drill {f['air_a_drill']} and LED {f['air_a_led']} across penalty scales.

## 3. Decision rules under uncertainty (proposed for discussion)

1. **Ask the carrier first.** Before optimising anything, find out whether a COD request for this vessel will be accepted and whether refusals are decided per vessel. That one fact decides whether the optimiser is worth running.
2. **If refusals are per vessel, spread the requests.** Do not put every diversion on one vessel call; in Case B the planner rule's two diversions share one vessel, so one refusal stops both.
3. **Fly only what replaces a future order.** Treat air freight as the hedge against refusal, but only for units that substitute a purchase order; otherwise the model does not support flying.
4. **Never decide on plan dates alone.** Compare plans across simulated delays and refusals; use the workbook to explain a plan, not to choose it.
5. **Call near-ties near-ties.** Where the model cannot separate plans (Case B), decide on what it leaves out (customer priority, carrier relationship) and write down why.
6. **Re-decide weekly** as the PortWatch signal and carrier answers update. The model is one decision over a fixed horizon.

## 4. Limitations

- The importer and all its numbers are invented. Shortage penalties are proxies for lost margin and goodwill, not cash.
- The refusal probability, the parameter that matters most, has no data behind it. Its structure (independent or per vessel) is assumed.
- One decision point, no rolling re-planning; unshipped purchase orders (mode change, split, defer) are not modelled.
- PortWatch disruption detection is retrospective: historical publication dates of observations are unknown.
- The critical reviews in `research/` are AI-generated, not professional validation.

## 5. Case A policies at a glance (SIMULATED, base set)

{f['table_a']}

Base set: correlated delays, every COD accepted. Mean and CVaR95 (average of the worst 5%) over 10,000 simulated scenarios, in AED. The workbook shows the plan-date (deterministic) totals. Lower is better; none of these is a saving. P5r(0.3) was decided assuming 30% refusal, so it looks worse here, where nothing is refused.

## 6. Proposed next steps (for the author to decide)

- Interview practitioners, carrier refusal of COD requests first (`deliverables/docs/interview-guide.md`).
- If a further experiment is run, register a refusal-aware planner rule as a comparator before seeing results.
- Replace the most influential assumptions (refusal structure, truck slots, whether air units replace orders) with sourced values, and label them.

<p class="foot">Protocol v2 SHA256 {f['sha'][:16]}... (frozen before results; deviations in protocol/DEVIATIONS.md). Maritime context: Source: International Monetary Fund, PortWatch, https://portwatch.imf.org (AIS data via the UN Global Platform); computed indicators DERIVED. Importer FICTIONAL; inputs ASSUMED; outputs SIMULATED.</p>
"""


def interview_md(f: dict) -> str:
    return f"""# Practitioner interview guide

> {BANNER}

**Purpose.** Test the assumptions that decide the model's answer, with people who make these calls: freight forwarders,
importer logistics managers, carrier customer-service desks and customs brokers in the UAE. We are not asking anyone to
validate results, and we never present the simulated differences as savings.

**Format.** About half an hour, video or phone. Ask permission before recording; offer anonymity; share no confidential
information about the interviewee's company in any output. Notes go in `decision-gap-journal.md` (anonymised).

## 0. Opening (2 min)
- Who we are, what the project is (a research publication on an invented importer), how notes will be used.
- "What does your role involve when a route like Hormuz becomes unreliable?"

## 1. Carrier refusal of change-of-destination requests (ask first; 10 min)
Why first: in the model, whether refusals happen per vessel or one box at a time decides whether the optimiser helps.
With independent refusals it stops being materially better at q = {f['a_notmat']} (Case A); with per-vessel refusals it
stays materially better at every q.
1. When an importer asks the carrier to change destination to Khor Fakkan or Fujairah, how often is it refused? Has that changed during the disruption?
2. Is the decision made per container, per bill of lading, or per vessel call? If one box on a vessel is refused, are the others?
3. How long does the answer take? Can a request be withdrawn or resubmitted?
4. What does a refusal cost: fees already paid, storage, a later arrival?
5. Do carriers ever impose discharge at an east-coast port without being asked? How is that communicated?

## 2. Where is the box? (eligibility; 5 min)
6. Which states matter in practice: not shipped, loaded, waiting outside the strait, already inside the Gulf, discharged? Which of them still allow a diversion?
7. Once a vessel is inside the Gulf, is a change of destination ever realistic?

## 3. Inland capacity (5 min)
8. How many bonded truck slots from Khor Fakkan to KEZAD can a mid-sized importer realistically secure in a week? Who allocates them?
9. Does the Etihad Rail freight service change that calculation yet?

## 4. Air freight and purchase orders (5 min)
The model's air freight goes to zero if air-freighted units are charged at purchase value, and comes back only when they
fully replace a future order.
10. When you fly stock in a disruption, does it replace a later sea order, or is it extra stock?
11. What air allotment is realistic per week (the model assumes {f['air_cap']} kg), and at what rate?

## 5. How the decision is actually made (5 min)
12. Who decides which containers to divert, and on what information? A spreadsheet, a rule of thumb, a call with the forwarder?
13. How often is the decision revisited?
14. Which shortages hurt most: a key customer, a project deadline, a contract penalty?

## 6. Signals (3 min)
15. Which signals do you watch (carrier advisories, port notices, AIS-based data such as IMF PortWatch)? How quickly do you act on them?

## 7. Close (2 min)
- "What did we not ask that we should have?"
- Ask whether they would review a short summary of how their answers changed the assumptions (no results claims).

## Interviewer checklist
- [ ] Say the importer is fictional and results are simulated.
- [ ] Ask the refusal questions before anything else.
- [ ] Record answers as assumptions to test, not as validation.
- [ ] Never quote a number from the model as a saving.
"""


def linkedin_md(f: dict) -> str:
    return f"""# LinkedIn post: DRAFT, NOT PUBLISHED

> Status: draft for Akash Gajjar to edit and decide on. It has not been posted and must not be posted by any
> automated process. Check every number against `engine/RESULTS.md` before use.

---

When a trade route breaks, should an importer trust an optimiser or a planner's rule of thumb?

For *Against the Current* I built a decision model for a fictional UAE importer facing the 2026 Strait of Hormuz
disruption: which containers to divert to Khor Fakkan, what to air-freight, and what happens when carriers say no.

What I found (importer FICTIONAL, inputs ASSUMED, results SIMULATED; not savings):
- With every diversion request accepted, a stochastic optimiser beat the better planner rule by {f['a_q0_adv']} in mean simulated cost.
- If carriers refuse requests independently, that edge was no longer material from roughly q = {f['a_qstar']} (Case A).
- If they refuse per vessel, it stayed materially better (about {f['a_corr']} in Case A).
- Against tests I registered before seeing any result, no optimiser passed: {f['n_fail']} of {f['n_cells']} primary cells failed.

The most useful question for a real importer turned out not to be "which algorithm?" but "how does your carrier decide
on change-of-destination requests?"

Maritime data: Source: International Monetary Fund, PortWatch, https://portwatch.imf.org (AIS data via the UN Global Platform). Code drafted with AI assistance; framing, assumptions and
interpretation are mine. [TODO(Akash): confirm this sentence matches contributions.md before posting.]

[TODO(Akash): link to the site and repository]
"""


# ---------------------------------------------------------------- tiny Markdown -> HTML for our own documents
def inline(s: str) -> str:
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\w)\*(.+?)\*(?!\w)", r"<em>\1</em>", s)
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    return s


def md_to_html(md: str) -> str:
    out, para, lst = [], [], None

    def flush():
        nonlocal para, lst
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para = []
        if lst:
            out.append(f"</{lst}>")
            lst = None

    for line in md.splitlines():
        s = line.strip()
        if not s:
            flush()
            continue
        if s.startswith("<p class="):
            flush()
            out.append(s.replace("<p class=\"foot\">", "<p class=\"foot\">"))
            continue
        m = re.match(r"^(#{1,3}) (.*)$", s)
        if m:
            flush()
            n = len(m.group(1))
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
            continue
        if s.startswith("> "):
            flush()
            out.append(f"<div class=\"banner\">{inline(s[2:])}</div>")
            continue
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(re.fullmatch(r"-+", c) for c in cells):
                continue
            if not out or not out[-1].startswith("<tr") and out[-1] != "</thead><tbody>":
                flush()
                out.append("<table><thead>")
                out.append("<tr>" + "".join(f"<th>{inline(c)}</th>" for c in cells) + "</tr>")
                out.append("</thead><tbody>")
            else:
                out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in cells) + "</tr>")
            continue
        if out and (out[-1].startswith("<tr") or out[-1] == "</thead><tbody>"):
            out.append("</tbody></table>")
        m = re.match(r"^(-|\d+\.) (.*)$", s)
        if m:
            kind = "ul" if m.group(1) == "-" else "ol"
            if para:
                out.append("<p>" + inline(" ".join(para)) + "</p>")
                para = []
            if lst != kind:
                if lst:
                    out.append(f"</{lst}>")
                out.append(f"<{kind}>")
                lst = kind
            out.append(f"<li>{inline(m.group(2))}</li>")
            continue
        if lst:
            out.append(f"</{lst}>")
            lst = None
        para.append(s)
    flush()
    if out and out[-1].startswith("<tr"):
        out.append("</tbody></table>")
    return "\n".join(out)


def page_html(body: str, title: str, font_scale: float = 1.0) -> str:
    fd = FONTS.as_uri()
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>
@font-face {{ font-family: "DM Sans"; src: url("{fd}/dm-sans-var.woff2") format("woff2"); font-weight: 100 1000; }}
@font-face {{ font-family: "Barlow Condensed"; src: url("{fd}/barlow-condensed-700.woff2") format("woff2"); font-weight: 700; }}
@font-face {{ font-family: "DM Mono"; src: url("{fd}/dm-mono-400.woff2") format("woff2"); font-weight: 400; }}
@page {{ size: A4; margin: 14mm 15mm 14mm 15mm; }}
html {{ font-size: {9.6 * font_scale:.2f}pt; }}
body {{ font-family: "DM Sans", Arial, sans-serif; color: #181C20; background: #FFFFFF; line-height: 1.36; margin: 0; }}
h1 {{ font-family: "Barlow Condensed", "Arial Narrow", sans-serif; font-weight: 700; font-size: 2.3rem; line-height: 1.05;
     margin: 0 0 .5rem; border-bottom: 3px solid #FF5A1F; padding-bottom: .35rem; }}
h2 {{ font-family: "Barlow Condensed", "Arial Narrow", sans-serif; font-weight: 700; font-size: 1.45rem; margin: .8rem 0 .25rem;
     color: #A8320B; text-transform: uppercase; letter-spacing: .02em; }}
p {{ margin: .25rem 0; }}
ul, ol {{ margin: .2rem 0 .3rem 1.1rem; padding: 0; }}
li {{ margin: .12rem 0; }}
code {{ font-family: "DM Mono", monospace; font-size: .9em; }}
.banner {{ border: 1px dashed #181C20; background: #F4F2EC; padding: .4rem .55rem; margin: .45rem 0; font-size: .93rem; }}
table {{ border-collapse: collapse; width: 100%; margin: .3rem 0; font-size: .92rem; }}
th {{ background: #181C20; color: #FFFFFF; text-align: left; padding: .2rem .35rem; font-weight: 600; }}
td {{ border-bottom: 1px solid #A7B8C2; padding: .18rem .35rem; }}
td:nth-child(n+5), th:nth-child(n+5) {{ text-align: right; font-family: "DM Mono", monospace; }}
.foot {{ margin-top: .7rem; border-top: 1px solid #181C20; padding-top: .3rem; font-size: .8rem; color: #5E7686; }}
</style></head><body>
{body}
</body></html>"""


def pdf_pages(path: Path) -> int:
    data = path.read_bytes()
    return len(re.findall(rb"/Type\s*/Page(?!s)", data))


def render_pdf(html_path: Path, pdf_path: Path) -> str:
    try:
        from playwright.sync_api import sync_playwright  # noqa: PLC0415
    except ImportError:
        return "skipped (playwright not installed)"
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page()
            pg.goto(html_path.as_uri())
            pg.wait_for_load_state("networkidle")
            pg.pdf(path=str(pdf_path), format="A4", print_background=True, prefer_css_page_size=True)
            b.close()
    except Exception as e:  # noqa: BLE001
        return f"skipped ({type(e).__name__}: {e})"
    return "ok"


def main() -> int:
    f = facts()
    docs = {
        HERE / "management-memo.md": memo_md(f),
        DOCS / "interview-guide.md": interview_md(f),
        DOCS / "linkedin-draft.md": linkedin_md(f),
    }
    bad = {p.name: unmatched_numbers(t) for p, t in docs.items()}
    bad = {k: v for k, v in bad.items() if v}
    if bad:
        raise SystemExit(f"Numbers not found in engine/RESULTS.md: {bad}")
    DOCS.mkdir(parents=True, exist_ok=True)
    for p, t in docs.items():
        p.write_text(t, encoding="utf-8")
        print(f"wrote {p.relative_to(REPO)}")

    memo = docs[HERE / "management-memo.md"]
    html_path = HERE / "management-memo.html"
    pdf_path = HERE / "management-memo.pdf"
    status, pages, scale = "", 0, 1.0
    for scale in (1.0, 0.97, 0.94, 0.91, 0.88):
        html_path.write_text(page_html(md_to_html(memo), "Management memo - Against the Current", scale),
                             encoding="utf-8")
        status = render_pdf(html_path, pdf_path)
        if status != "ok":
            break
        pages = pdf_pages(pdf_path)
        if pages <= 2:
            break
    print(f"wrote {html_path.relative_to(REPO)}")
    if status == "ok":
        print(f"wrote {pdf_path.relative_to(REPO)} ({pages} pages, font scale {scale})")
        if pages != 2:
            raise SystemExit(f"memo PDF has {pages} pages; expected 2")
    else:
        print(f"PDF {status}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
