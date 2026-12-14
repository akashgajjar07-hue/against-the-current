// Response Lab (Simple layer): strategy comparison, refusal dial, emergency stock, verdict.
// Every number is read from site/data/model/*.json. Nothing is interpolated; the dial offers exactly the 11 tested q values.
import { d3, load, $, el, fmt } from "./util.js";

const PLAIN = {
  P0: "Wait with everything", P2: "Days-of-cover rule", "P2+": "Stronger rule", P3: "Service-first optimiser", P4: "Plan-date optimiser",
  P5: "Average-cost optimiser", P6: "Downside-protecting optimiser", "P5r(0.3,independent)": "Refusal-aware optimiser",
  "P6r(0.3,independent)": "Downside optimiser told 30% will be refused", "P5r(0.3,correlated)": "Optimiser told 30% will be refused (same-ship)",
};
const PRIMARY = ["P0", "P2", "P2+", "P5", "P6", "P5r(0.3,independent)"];
const SKU = { A_drill: "Drill kits", B_adhes: "Tile adhesive", C_LED: "LED panels" };
const code = () => "";
const airText = (a) => { const t = Object.entries(a || {}).filter(([, u]) => u).map(([s, u]) => `${fmt.int(u)} ${SKU[s].toLowerCase()}`); return t.length ? t.join(" + ") : "none"; };
const LABEL = {
  optimiser_material: "Meaningful modelled cost advantage",
  no_material_difference: "No meaningful difference established",
  heuristic_better: "The rule is meaningfully cheaper",
};

export async function initLab() {
  const [rb, pol, fr, acc, eco] = await Promise.all([load("model/results_base.json"), load("model/policies.json"), load("model/frontier.json"), load("model/acceptance.json"), load("model/economics.json")]);
  safer(rb.data);
  compare(rb.data, pol.data);
  dial(fr.data);
  emergency(eco.data);
  verdict(acc.data);
}

// ---------------- strategy comparison ----------------
function compare(R, POL) {
  const root = $("#compare");
  if (!root) return;
  let cid = "B", a = "P2", b = "P5";
  const draw = () => {
    const P = R.cases[cid].policies, meta = Object.fromEntries(POL.cases[cid].map((p) => [p.id, p]));
    const ids = R.cases[cid].order;
    if (!ids.includes(a)) a = "P2"; if (!ids.includes(b)) b = "P5";
    const sel = (cur, setter, label) => {
      const s = el("select", { id: `cmp-${label}`, "aria-label": `Strategy ${label.toUpperCase()}`, onchange: (e) => { setter(e.target.value); draw(); } },
        el("optgroup", { label: "Main strategies" }, PRIMARY.filter((i) => ids.includes(i)).map((i) => el("option", { value: i, selected: i === cur }, PLAIN[i]))),
        el("optgroup", { label: "More strategies" }, ids.filter((i) => !PRIMARY.includes(i)).map((i) => el("option", { value: i, selected: i === cur, title: `Policy ${i} in the exports` }, PLAIN[i]))));
      return s;
    };
    const metrics = [
      ["mean", "Average modelled cost (eight weeks)", "Includes assumed holding and shortage penalties. A model score, not cash.", fmt.int],
      ["cvar95", "Worst-5% cost", "Average of the most expensive 5% of simulated eight-week totals.", fmt.int],
      ["spend", "Direct spending in the model: container route costs plus air freight", "Not goods purchases, storage or shortage penalties.", fmt.int],
      ["fill", "Share of demand served straight from stock", "Weeks 1 to 8. Late orders are not counted as met, and not assumed lost.", fmt.pct],
    ];
    const cols = PRIMARY.filter((i) => ids.includes(i));
    const gridRow = ([m, label, hint, f]) => {
      const mx = Math.max(...cols.map((i) => P[i][m]));
      return el("tr", {}, el("th", { scope: "row" }, label, el("span", { class: "sg-hint" }, hint)),
        cols.map((i) => el("td", { class: i === a ? "is-a" : i === b ? "is-b" : "", "data-policy": i, "data-metric": m },
          el("span", { class: "t-mono" }, f(P[i][m])), el("span", { class: "sg-bar", "aria-hidden": "true" }, el("i", { style: `width:${mx ? P[i][m] / mx * 100 : 0}%` })))));
    };
    const extra = [a, b].filter((i) => !cols.includes(i));
    const diffs = Object.keys(SKU).map((s) => [s, (P[b].fill_by_sku[s] - P[a].fill_by_sku[s]) * 100]);
    const dmax = Math.max(1, ...diffs.map(([, d]) => Math.abs(d)));
    const diffRow = ([s, d]) => {
      const r = Math.round(d * 10) / 10, word = r > 0 ? "better" : r < 0 ? "worse" : "no change";
      return el("li", { class: r > 0 ? "is-up" : r < 0 ? "is-down" : "", "data-sku": s }, el("span", { class: "av-name" }, SKU[s]),
        el("span", { class: "av-track", "aria-hidden": "true" }, el("i", { style: `width:${Math.abs(d) / dmax * 50}%` })),
        el("span", { class: "av-v t-mono" }, `${r > 0 ? "+" : r < 0 ? "−" : ""}${Math.abs(r).toFixed(1)} points, ${word}`));
    };
    const ups = diffs.filter(([, d]) => d >= 0.05).map(([s]) => SKU[s].toLowerCase()), downs = diffs.filter(([, d]) => d <= -0.05).map(([s]) => SKU[s].toLowerCase());
    const trade = a === b ? "Pick two different strategies to see the difference."
      : `${PLAIN[b]}, compared with ${PLAIN[a]}: ${ups.length ? `more demand served from stock for ${ups.join(" and ")}` : "no product served better"}; ${downs.length ? `less for ${downs.join(" and ")}` : "none served worse"}. Demand not served that week waits; it is not treated as a lost sale.`;
    root.replaceChildren(
      el("p", { class: "ts-scope" }, el("strong", {}, "Same test for every strategy: "), `${cid === "B" ? "Main scenario" : "Check scenario"}, delays correlated, every diversion request accepted  (no requests refused), the same 10,000 futures. This holds even for the optimiser that is told the refusal rate, which was designed for a 30% refusal world.`),
      el("div", { class: "chart-controls", role: "group", "aria-label": "Case" },
        ["A", "B"].map((c) => el("button", { class: "btn btn-secondary btn-sm", type: "button", "aria-pressed": String(c === cid), onclick: () => { cid = c; draw(); } }, c === "B" ? "Main scenario: delays move together" : "Check scenario"))),
      el("div", { class: "cmp-pick" }, el("label", {}, "Strategy A ", sel(a, (v) => (a = v), "a")), el("label", {}, "Strategy B ", sel(b, (v) => (b = v), "b"))),
      el("div", { class: "cmp-grid sg-wrap", tabindex: "0", role: "region", "aria-label": "Strategy grid" },
        el("table", { class: "sg" }, el("thead", {}, el("tr", {}, el("td", {}), cols.map((i) => el("th", { scope: "col", class: i === a ? "is-a" : i === b ? "is-b" : "" }, PLAIN[i], i === a ? el("span", { class: "sg-tag" }, "A") : i === b ? el("span", { class: "sg-tag" }, "B") : "")))),
          el("tbody", {}, metrics.map(gridRow)))),
      extra.length ? el("p", { class: "t-small sg-extra" }, extra.map((i) => `${PLAIN[i]}: average AED ${fmt.int(P[i].mean)}, worst-5% AED ${fmt.int(P[i].cvar95)}, direct spending AED ${fmt.int(P[i].spend)}, served ${fmt.pct(P[i].fill)}. `)) : "",
      el("div", { class: "av" }, el("h4", {}, `Which products are better or worse off with ${PLAIN[b]}?`),
        el("p", { class: "t-small t-muted" }, "Change in the share of demand served from stock, percentage points, B minus A."),
        el("ul", { class: "av-list" }, diffs.map(diffRow)), el("p", {}, trade)),
      el("dl", { class: "cmp-plan" }, [[a, "A"], [b, "B"]].map(([id, k]) => el("div", {}, el("dt", {}, `${k}: ${PLAIN[id]}`),
        el("dd", {}, `Diverts ${meta[id].diverted.length ? meta[id].diverted.join(" + ") : "nothing"}; air freight: ${airText(meta[id].air)}.`)))),
      a !== b && ["P2+", "P3"].every((x) => [a, b].includes(x)) ? el("p", { class: "t-small" }, "P2+ and P3 score the same in the main scenario's base test but are different methods, and they pick different adhesive boxes (K2 versus K3). They are not merged.") : "",
      el("p", { class: "t-small t-muted" }, "Differences between averages are Monte Carlo estimates under assumed inputs, not realised cash."));
  };
  draw();
}

// ---------------- refusal dial ----------------
function dial(F) {
  const root = $("#dial");
  if (!root) return;
  const qs = F.q_grid, mat = F.materiality;
  let cid = "B", model = "independent", qi = 3;
  const MODEL = { independent: "Each request is refused separately", correlated: "One decision per ship: all requests on a ship share it" };
  const draw = () => {
    const pts = F.cases[cid].models[model].points, p = pts[qi];
    const best = p.best_heuristic, A = p.eval[best], O = p.eval.P5r, d = p.paired_P5r_vs_best;
    const rule = PLAIN[best], cheaper = d.diff_mean < 0;
    const share = p.q === 0 ? "If no requests are refused" : p.q === 1 ? "If every request is refused" : `If ${Math.round(p.q * 10)} in 10 requests are refused`;
    const implication = `${share}, the optimiser’s plan is about ${fmt.pct(Math.abs(p.rel_advantage))} (AED ${fmt.int(Math.abs(d.diff_mean))}) ${cheaper ? "cheaper" : "dearer"} than the best simple rule — ${p.label === "no_material_difference" ? "not a meaningful difference" : "a meaningful difference"}.`;
    const plot = el("div", { class: "dial-svg" });
    root.replaceChildren(
      el("div", { class: "chart-controls", role: "group", "aria-label": "Case" }, ["A", "B"].map((c) => el("button", { class: "btn btn-secondary btn-sm", type: "button", "aria-pressed": String(c === cid), onclick: () => { cid = c; draw(); } }, c === "B" ? "Main scenario: delays move together" : "Check scenario")),
        Object.keys(MODEL).map((m) => el("button", { class: "btn btn-secondary btn-sm", type: "button", "aria-pressed": String(m === model), onclick: () => { model = m; draw(); } }, m === "independent" ? "Independent refusals" : "Same-ship refusals"))),
      el("p", { class: "t-small t-muted" }, `${MODEL[model]}. Default view: main scenario, independent, 30%. The default shows the trade-off; 30% is not an estimate of any real carrier's behaviour.`),
      el("div", { class: "dial-ctl" }, el("p", { class: "dial-lab" }, "If this share of diversion requests is refused: ", el("strong", { class: "t-mono" }, fmt.pct0(p.q))),
        el("div", { class: "dial-btns", role: "group", "aria-label": "Share of diversion requests refused" }, qs.map((q, i) => el("button", { class: "btn btn-secondary btn-sm", type: "button", "aria-pressed": String(i === qi), "data-i": i, onclick: () => { qi = i; draw(); root.querySelector(`[data-i="${i}"]`).focus(); } }, `${Math.round(q * 100)}%`))),
        el("p", { class: "t-small t-muted" }, "Only these eleven tested points exist. Nothing is drawn or estimated between them.")),
      el("div", { class: `dial-out ${p.label === "optimiser_material" ? "is-yes" : "is-no"}`, "aria-live": "polite" },
        el("p", { class: "dial-say" }, implication),
        el("p", { class: "dial-verdict" }, LABEL[p.label]),
        el("p", { class: "dial-nums" }, `Average modelled cost: best simple rule (${rule}) AED ${fmt.int(A.mean)}; the optimiser that knows the refusal rate AED ${fmt.int(O.mean)}.`),
        el("p", { class: "t-small" }, `The simulation's own margin of error runs from ${fmt.signed(d.ci_low)} to ${fmt.signed(d.ci_high)} AED. It reflects sampling wobble, not real-world uncertainty.`),
        el("details", { class: "research" }, el("summary", {}, "How this was calculated"), el("div", {},
          el("p", { class: "t-small" }, `Paired difference ${fmt.signed(d.diff_mean)} ± ${fmt.int(d.ci95_half)} AED (95% confidence interval), the optimiser being cheaper in ${fmt.pct0(d.p_better)} of futures. Best rule: ${best}. Optimiser: optimiser told in advance, assuming ${fmt.pct0(p.q)} refusal.`),
          el("p", { class: "t-small" }, `Optimiser plan: diverts ${p.P5r.diverted}; air freight ${airText(p.P5r.air)}. ${rule} diverts and flies what its rule says, because it does not know the refusal rate.`)))),
      plot,
      el("ul", { class: "dot-key", "aria-label": "Chart key" },
        el("li", {}, el("i", { class: "k-yes" }), "Meaningful difference (filled teal)"),
        el("li", {}, el("i", { class: "k-no" }), "No meaningful difference (hollow navy)"),
        pts.some((x) => x.label === "heuristic_better") ? el("li", {}, el("i", { class: "k-rule" }), "The rule is meaningfully cheaper (filled orange)") : "",
        el("li", {}, "Whiskers: 95% confidence interval")),
      el("ul", { class: "caveats" },
        el("li", {}, "Fairness note: the optimiser is told the refusal rate; the two simple rules are not, and a simple rule that is told was not tested."),
        el("li", {}, "At high refusal rates much of the optimiser's edge is extra air freight."),
        el("li", {}, `"Meaningful" means the confidence interval excludes zero and the advantage is at least ${Math.round(mat * 100)}% of the rule's cost. It is not a general quality verdict.`),
        el("li", {}, "Points are not monotone, and that is shown as it is."),
        cid === "B" ? el("li", {}, "The main scenario's best diversion pair is a near-tie that flips with the penalty scale and sampling seed; no single pair is uniquely best.") : ""));
    dotplot(plot, pts, qi);
  };
  // Advantage as a share of the rule's mean cost; up = optimiser cheaper. Estimate and both interval ends use the same transform.
  const adv = (p) => {
    const d = p.paired_P5r_vs_best, H = p.eval[p.best_heuristic].mean;
    return { est: -d.diff_mean / H * 100, lo: -d.ci_high / H * 100, hi: -d.ci_low / H * 100 };
  };
  function dotplot(host, pts, sel) {
    const W = Math.max(280, Math.min(960, host.clientWidth || 720)), H = W < 520 ? 320 : 360, m = { l: 46, r: 12, t: 34, b: 50 };
    const all = cid === "A" || cid === "B" ? Object.values(F.cases[cid].models).flatMap((x) => x.points).map(adv) : [];
    const lo = Math.min(0, Math.floor(d3.min(all, (v) => v.lo) / 5) * 5), hi = Math.ceil(d3.max(all, (v) => v.hi) / 5) * 5;
    const x = (i) => m.l + 10 + (i / (pts.length - 1)) * (W - m.l - m.r - 20), y = d3.scaleLinear().domain([lo, hi]).range([H - m.b, m.t]);
    const svg = d3.select(host).append("svg").attr("viewBox", `0 0 ${W} ${H}`).attr("role", "img")
      .attr("aria-label", "How much cheaper the optimiser is than the best simple rule, in percent, at each of the eleven tested refusal rates, with 95% intervals. Up means the optimiser is cheaper.");
    for (let t = lo; t <= hi; t += 5) {
      svg.append("line").attr("x1", m.l).attr("x2", W - m.r).attr("y1", y(t)).attr("y2", y(t)).attr("stroke", t === 0 ? "#123746" : "#DDE8ED").attr("stroke-width", t === 0 ? 1.5 : 1);
      svg.append("text").attr("class", "dot-tick").attr("data-tick", t).attr("x", m.l - 8).attr("y", y(t) + 4.5).attr("text-anchor", "end").text(`${t}%`);
    }
    svg.append("line").attr("class", "dot-threshold").attr("x1", m.l).attr("x2", W - m.r).attr("y1", y(mat * 100)).attr("y2", y(mat * 100)).attr("stroke", "#123746").attr("stroke-width", 1.5).attr("stroke-dasharray", "7 5");
    svg.append("text").attr("class", "dot-tick").attr("x", m.l).attr("y", 16).text(`Dashed line: meaningful-difference threshold (${Math.round(mat * 100)}%)`);
    pts.forEach((p, i) => {
      const v = adv(p), on = i === sel;
      const g = svg.append("g").attr("class", `dot-pt ${p.label}${on ? " is-sel" : ""}`).attr("data-q", p.q).attr("data-est", v.est).attr("data-lo", v.lo).attr("data-hi", v.hi);
      if (on) g.append("rect").attr("x", x(i) - 12).attr("y", m.t - 4).attr("width", 24).attr("height", H - m.t - m.b + 8).attr("fill", "#F97316").attr("opacity", 0.14);
      for (const [y1, y2, x1, x2] of [[v.lo, v.hi, 0, 0], [v.lo, v.lo, -5, 5], [v.hi, v.hi, -5, 5]]) g.append("line").attr("x1", x(i) + x1).attr("x2", x(i) + x2).attr("y1", y(y1)).attr("y2", y(y2)).attr("stroke", "#123746").attr("stroke-width", 1.5);
      g.append("circle").attr("cx", x(i)).attr("cy", y(v.est)).attr("r", on ? 8 : 5.5)
        .attr("fill", p.label === "optimiser_material" ? "#007C83" : p.label === "heuristic_better" ? "#F97316" : "#fff").attr("stroke", "#123746").attr("stroke-width", on ? 3 : p.label === "no_material_difference" ? 2 : 1)
        .append("title").text(`${fmt.pct0(p.q)} refused: ${v.est.toFixed(1)}% (${v.lo.toFixed(1)} to ${v.hi.toFixed(1)}). ${LABEL[p.label]}.`);
      if (on) g.append("text").attr("class", "dot-val").attr("x", x(i)).attr("y", y(v.hi) - 9).attr("text-anchor", "middle").text(`${v.est.toFixed(1)}%`);
      if (W >= 520 || i % 2 === 0) svg.append("text").attr("class", "dot-tick").attr("x", x(i)).attr("y", H - 28).attr("text-anchor", "middle").text(`${Math.round(p.q * 100)}%`);
    });
    svg.append("text").attr("class", "dot-tick").attr("x", (m.l + W - m.r) / 2).attr("y", H - 6).attr("text-anchor", "middle").text("Share of requests refused (tested points)");
  }
  draw();
  document.addEventListener("atc:resize", draw);
}

// ---------------- emergency stock ----------------
function emergency(E) {
  const root = $("#emergency");
  if (!root) return;
  const P5 = E.cases.A.optimisers.P5, ex = P5.experiments;
  const un = P5.untreated.air, unTot = Object.values(un).reduce((a, b) => a + b, 0);
  const eA = ex["E-A"][0], eC1 = ex["E-C"].find((x) => x.treatment.phi === 1);
  const states = [
    ["Freight only", `${fmt.int(unTot)} units`, `The base model charges the plane ticket by weight and nothing for the goods. The optimiser flies ${fmt.int(un.A_drill)} drill kits and ${fmt.int(un.C_LED)} LED panels.`, null],
    ["Buy the goods too, replace nothing", `${fmt.int(eA.air_units_total)} units`, "Charge the purchase value of every flown unit as an extra cost. The optimiser, re-run, stops flying stock.", fmt.int(eA.metrics.treated.mean)],
    ["Flown stock replaces a future order", `${fmt.int(eC1.air_units_total)} units`, "If each flown unit replaces one the importer would have ordered anyway, the goods cost cancels and the freight-only answer returns.", fmt.int(eC1.metrics.treated.mean)],
  ];
  root.replaceChildren(el("div", { class: "emg-grid" }, states.map(([t, n, txt, mean], i) => el("div", { class: "emg-card", "data-i": i },
    el("p", { class: "t-kicker" }, `State ${i + 1}`), el("h4", {}, t), el("p", { class: "emg-n t-mono" }, n), el("p", {}, txt),
    mean ? el("p", { class: "t-small t-muted" }, `Average modelled cost with that accounting: AED ${mean}`) : el("p", { class: "t-small t-muted" }, "No purchase cost charged")))),
    el("p", { class: "t-small t-muted" }, "Check scenario, average-cost optimiser, each state a separate re-optimised experiment. It does not prove that flying stock only makes sense when it replaces an order. Partial replacement, backlog charges and main scenario are in the full results."));
}

// ---------------- verdict ----------------
function verdict(A) {
  const root = $("#verdict");
  if (!root) return;
  const cells = [];
  for (const [cid, c] of Object.entries(A.cases)) for (const [pid, p] of Object.entries(c.primary)) for (const v of ["v1", "v2"]) cells.push({ cid, pid, v, r: p[v] });
  const n = cells.length, pass = cells.filter((c) => c.r.passed).length;
  const v2 = cells.filter((c) => c.v === "v2");
  const count = (k) => v2.filter((c) => c.r[k].passed).length;
  const tests = [["i", "Cheaper than the better rule, by a margin that matters"], ["ii", "Worst-5% cost no more than 5% above the rule’s"], ["iii", "Every product keeps a decent service level"], ["iv", "Still holds in at least 3 of 4 stress tests"]];
  const b = A.cases.B.primary;
  const variants = ["P5", "P6", "P5r(0.3,independent)", "P6r(0.3,independent)"];
  const SHORTV = ["Average-cost optimiser", "Downside-protecting optimiser", "Refusal-aware optimiser", "Downside optimiser told 30% will be refused"];
  const cols = ["A", "B"].flatMap((cid) => variants.map((pid, i) => ({ cid, pid, n: i + 1, r: A.cases[cid].primary[pid].v2 })));
  const mark = (ok) => [el("span", { class: "vg-mark", "aria-hidden": "true" }, ok ? "✓" : "✗"), el("span", { class: "vg-word" }, ok ? "Pass" : "Fail")];
  root.replaceChildren(
    el("p", {}, "The tests were fixed before any result was computed. Each column is one optimiser in one case, under the revised rules."),
    el("div", { class: "vg-wrap", tabindex: "0", role: "region", "aria-label": "Verdict grid" }, el("table", { class: "vg" },
      el("colgroup", {}, el("col", { class: "vg-c0" }), cols.map(() => el("col", {})), el("col", { class: "vg-cn" })),
      el("thead", {}, el("tr", {}, el("td", {}), el("th", { scope: "colgroup", colspan: 4 }, "Check scenario"), el("th", { scope: "colgroup", colspan: 4 }, "Main scenario"), el("td", {})),
        el("tr", {}, el("th", { scope: "col" }, "Test"), cols.map((c) => el("th", { scope: "col", title: `${c.cid === "B" ? "Main scenario" : "Check scenario"}: ${SHORTV[c.n - 1]}` }, String(c.n))), el("th", { scope: "col" }, "Passed"))),
      el("tbody", {}, tests.map(([k, q]) => el("tr", { "data-test": k }, el("th", { scope: "row" }, q),
        cols.map((c) => el("td", { class: c.r[k].passed ? "is-pass" : "is-fail", "data-case": c.cid, "data-policy": c.pid }, mark(c.r[k].passed))),
        el("td", { class: "vg-total t-mono" }, `${count(k)} of ${v2.length}`)))))),
    el("p", { class: "t-small" }, "✓ pass · ✗ fail. Column numbers:"),
    el("ol", { class: "vg-key" }, SHORTV.map((t) => el("li", {}, t))),
    el("p", { class: "verdict-big" }, el("span", { class: "t-mono" }, `${pass} of ${n}`), " met all four (both protocol versions)."),
    el("p", { class: "t-small" }, `Closest calls, with no criterion that ranks them: the main scenario's optimiser that is told the refusal rate passes 3 of 4 revised tests but holds in only ${b["P5r(0.3,independent)"].v2.iv.n_hold} of 4 stress tests (${b["P5r(0.3,independent)"].v2.iv.required} needed). The main scenario's average-cost optimiser also passes 3 of 4 (it holds in ${b.P5.v2.iv.n_hold}).`),
    el("p", { class: "t-small" }, "Service nuance: the 70% adhesive floor in check scenario is reachable (a service-first plan reaches 77.9%), but none of the tested cost or risk optimisers reached it, and the service-first plan costs more. It was not run through the full test."),
    el("h4", {}, "A planner's checklist before recommending any plan"),
    el("ul", { class: "checklist" }, ["Check current stock and what each box really contains.", "Check whether the carrier will actually accept a change of destination, and on what terms.", "Check truck, port and handling capacity.", "Get real quotes, not the assumed ones used here.", "Test demand and arrival assumptions against your own data.", "Decide the service level each product needs.", "Look at the worst-5% cost, not only the average.", "Write down every assumption; none of this has been validated with practitioners."].map((t) => el("li", {}, t))));
}

// ---------------- "Cheaper doesn't always mean safer" ----------------
function safer(R) {
  const root = $("#safer-chart");
  if (!root) return;
  const P = R.cases.B.policies, ids = PRIMARY.filter((i) => P[i]);
  let a = "P2", b = "P5";
  const draw = () => {
    const call = (title, k, where) => {
      const d = P[b][k] - P[a][k];
      return el("div", { class: "sf-group" }, el("h3", {}, title),
        el("p", { class: `sf-call ${d < 0 ? "is-good" : d > 0 ? "is-bad" : ""}` }, el("strong", { class: "t-num" }, fmt.int(Math.abs(d))), ` AED ${d < 0 ? "lower" : d > 0 ? "higher" : "difference"} ${where}`,
          el("span", { class: "sf-who" }, `${PLAIN[b]} against ${PLAIN[a]}`)));
    };
    const dm = P[b].mean - P[a].mean, dw = P[b].cvar95 - P[a].cvar95;
    const lesson = a === b ? "Pick two different strategies."
      : dm * dw < 0 ? `The lesson for a business: ${PLAIN[dm < 0 ? b : a]} is cheaper on average, but ${PLAIN[dm < 0 ? a : b]} holds up better when things go badly. Decide how much a bad outcome would hurt before choosing.`
        : `The lesson for a business: under these assumptions ${PLAIN[dm < 0 ? b : a]} is no worse on either measure.`;
    const pick = (cur, set, label) => el("label", {}, `${label} `, el("select", { id: `sf-${label === "Compare" ? "a" : "b"}`, onchange: (e) => { set(e.target.value); draw(); $(`#sf-${label === "Compare" ? "a" : "b"}`).focus(); } },
      ids.map((i) => el("option", { value: i, selected: i === cur }, PLAIN[i]))));
    const plot = el("div", { class: "sf-slope" });
    root.replaceChildren(el("div", { class: "cmp-pick" }, pick(a, (v) => (a = v), "Compare"), pick(b, (v) => (b = v), "with")),
      plot,
      el("table", { class: "sf-table" }, el("thead", {}, el("tr", {}, el("th", { scope: "col" }, "Modelled cost, AED"), el("th", { scope: "col" }, "On average"), el("th", { scope: "col" }, "Average of the worst 5%"))),
        el("tbody", {}, [[a, "is-a"], [b, "is-b"]].map(([id, cls]) => el("tr", { class: cls, "data-policy": id }, el("th", { scope: "row" }, el("i", { "aria-hidden": "true" }), PLAIN[id]), el("td", { class: "t-num" }, fmt.int(P[id].mean)), el("td", { class: "t-num" }, fmt.int(P[id].cvar95)))))),
      el("div", { class: "sf-grid" }, call("On average", "mean", "on average"), call("When things go badly", "cvar95", "in the worst 5%")),
      el("p", { class: "sf-take" }, lesson));
    slope(plot);
  };
  function slope(plot) {
    const W = Math.max(280, Math.min(960, plot.clientWidth || 720)), H = W < 520 ? 320 : 380, m = { t: 48, r: W < 520 ? 66 : 150, b: 20, l: W < 520 ? 66 : 150 };
    const vals = [a, b].flatMap((i) => [P[i].mean, P[i].cvar95]), pad = (d3.max(vals) - d3.min(vals)) * 0.12 || 1;
    const ys = d3.scaleLinear().domain([d3.min(vals) - pad, d3.max(vals) + pad]).range([H - m.b, m.t]); // both lines share this scale
    const x0 = m.l, x1 = W - m.r;
    const svg = d3.select(plot).append("svg").attr("viewBox", `0 0 ${W} ${H}`).attr("role", "img")
      .attr("aria-label", `${[a, b].map((i) => `${PLAIN[i]}: AED ${fmt.int(P[i].mean)} on average, AED ${fmt.int(P[i].cvar95)} in the worst 5%`).join(". ")}.`);
    for (const [x, t] of [[x0, "On average"], [x1, W < 520 ? "Worst 5%" : "Average of the worst 5%"]]) {
      svg.append("line").attr("x1", x).attr("x2", x).attr("y1", m.t - 12).attr("y2", H - m.b).attr("stroke", "#B5CBD5");
      svg.append("text").attr("class", "sf-axis").attr("x", x).attr("y", 20).attr("text-anchor", "middle").text(t);
    }
    const lines = a === b ? [[a, "#123746", null]] : [[a, "#123746", null], [b, "#B84316", "9 5"]];
    for (const [id, colour, dash] of lines) {
      const y0 = ys(P[id].mean), y1 = ys(P[id].cvar95);
      svg.append("line").attr("class", "sf-line").attr("data-policy", id).attr("x1", x0).attr("x2", x1).attr("y1", y0).attr("y2", y1).attr("stroke", colour).attr("stroke-width", 3.5).attr("stroke-dasharray", dash);
      const other = id === a ? b : a;
      for (const [x, y, k, dx, an] of [[x0, y0, "mean", -12, "end"], [x1, y1, "cvar95", 12, "start"]]) {
        const above = P[id][k] >= P[other][k];
        svg.append("circle").attr("cx", x).attr("cy", y).attr("r", 6).attr("fill", colour);
        svg.append("text").attr("class", "sf-val").attr("x", x + dx).attr("y", y + (a === b ? 5 : above ? -3 : 13)).attr("text-anchor", an).attr("fill", colour).text(fmt.int(P[id][k]));
      }
    }
    const d0 = P[b].mean - P[a].mean, d1 = P[b].cvar95 - P[a].cvar95;
    if (d0 * d1 < 0) {
      const t = d0 / (d0 - d1), cx = x0 + (x1 - x0) * t, cy = ys(P[a].mean) + (ys(P[a].cvar95) - ys(P[a].mean)) * t;
      const cheap = d0 < 0 ? b : a;
      svg.append("circle").attr("class", "sf-cross").attr("cx", cx).attr("cy", cy).attr("r", 9).attr("fill", "none").attr("stroke", "#123746").attr("stroke-width", 2);
      const g = svg.append("g").attr("class", "sf-cross-label");
      const tx = Math.max(x0 + 110, Math.min(x1 - 110, cx)), ty = Math.max(m.t + 4, cy - 76);
      g.append("text").attr("x", tx).attr("y", ty).attr("text-anchor", "middle").text(`${PLAIN[cheap]}:`);
      g.append("text").attr("x", tx).attr("y", ty + 17).attr("text-anchor", "middle").text("cheaper on average, dearer when things go badly");
      if (W < 520) g.select("text:last-child").text("cheaper on average,").clone().attr("y", ty + 34).text("dearer when things go badly");
    }
  }
  document.addEventListener("atc:resize", () => draw());
  draw();
}
