// Response Lab (Simple layer): strategy comparison, refusal dial, emergency stock, verdict.
// Every number is read from site/data/model/*.json. Nothing is interpolated; the dial offers exactly the 11 tested q values.
import { C } from "./charts.js";
import { load, $, el, fmt } from "./util.js";

const PLAIN = {
  P0: "Wait with everything", P2: "Days-of-cover rule", "P2+": "Stronger rule", P3: "Service-first optimiser", P4: "Plan-date optimiser",
  P5: "Average-cost optimiser", P6: "Downside-risk optimiser", "P5r(0.3,independent)": "Optimiser told 30% will be refused",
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
      ["mean", "Average modelled 8-week cost", "Average over 10,000 simulated futures. Includes assumed holding and shortage penalties, so it is a model score, not cash."],
      ["cvar95", "Worst-5% eight-week cost", "Average of the most expensive 5% of those futures (CVaR95)."],
      ["spend", "Direct spend in the model", "Transport plus air freight only. Not a full business cost."],
    ];
    const row = (m, label, hint) => {
      const va = P[a][m], vb = P[b][m], mx = Math.max(va, vb);
      return el("div", { class: "cmp-metric" }, el("h4", {}, label), el("p", { class: "t-small t-muted" }, hint),
        [[a, va, "A"], [b, vb, "B"]].map(([id, v, k]) => el("div", { class: `cmp-bar cmp-${k}` }, el("span", { class: "cmp-name" }, PLAIN[id], code(id)),
          el("span", { class: "cmp-track", role: "img", "aria-label": `${PLAIN[id]}: AED ${fmt.int(v)}` }, el("i", { style: `width:${v / mx * 100}%` })), el("span", { class: "t-mono" }, fmt.int(v)))));
    };
    const fillRow = (key, label) => {
      const g = (id) => key === "fill" ? P[id].fill : P[id].fill_by_sku[key];
      return el("div", { class: "cmp-fill" }, el("span", {}, label), [a, b].map((id, k) => el("span", { class: `cmp-track cmp-${k ? "B" : "A"}` }, el("i", { style: `width:${g(id) * 100}%` }), el("b", { class: "t-mono" }, fmt.pct(g(id))))));
    };
    root.replaceChildren(
      el("p", { class: "ts-scope" }, el("strong", {}, "Same test for every strategy: "), `Case ${cid}, delays correlated, every diversion request accepted (q = 0), the same 10,000 futures. This holds even for the optimiser that is told the refusal rate, which was designed for a 30% refusal world; its result in that world is in the dial above.`),
      el("div", { class: "chart-controls", role: "group", "aria-label": "Case" },
        ["A", "B"].map((c) => el("button", { class: "btn btn-secondary btn-sm", type: "button", "aria-pressed": String(c === cid), onclick: () => { cid = c; draw(); } }, c === "B" ? "Case B · flagship" : "Case A · reproduction"))),
      el("div", { class: "cmp-pick" }, el("label", {}, "Strategy A ", sel(a, (v) => (a = v), "a")), el("label", {}, "Strategy B ", sel(b, (v) => (b = v), "b"))),
      el("div", { class: "cmp-grid" }, metrics.map(([m, l, h]) => row(m, l, h))),
      el("div", { class: "cmp-service" }, el("h4", {}, "Service: share of demand met straight from stock"),
        el("p", { class: "t-small t-muted" }, "Weeks 1 to 8. Late orders are not counted as met that week, and they are not assumed lost."),
        el("div", { class: "cmp-key t-small" }, el("span", { class: "k-a" }, `A: ${PLAIN[a]}`), el("span", { class: "k-b" }, `B: ${PLAIN[b]}`)),
        fillRow("fill", "All products"), Object.keys(SKU).map((s) => fillRow(s, SKU[s]))),
      el("dl", { class: "cmp-plan" }, [[a, "A"], [b, "B"]].map(([id, k]) => el("div", {}, el("dt", {}, `${k}: ${PLAIN[id]}`),
        el("dd", {}, `Diverts ${meta[id].diverted.length ? meta[id].diverted.join(" + ") : "nothing"}; air freight: ${airText(meta[id].air)}.`)))),
      a !== b && ["P2+", "P3"].every((x) => [a, b].includes(x)) ? el("p", { class: "t-small" }, "P2+ and P3 score the same in Case B's base test but are different methods, and they pick different adhesive boxes (K2 versus K3). They are not merged.") : "",
      el("p", { class: "t-small t-muted" }, "Differences between averages are Monte Carlo estimates under assumed inputs, not realised savings."));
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
    const meaningful = p.label === "optimiser_material";
    const rule = PLAIN[best];
    root.replaceChildren(
      el("div", { class: "chart-controls", role: "group", "aria-label": "Case" }, ["A", "B"].map((c) => el("button", { class: "btn btn-secondary btn-sm", type: "button", "aria-pressed": String(c === cid), onclick: () => { cid = c; draw(); } }, c === "B" ? "Case B · flagship" : "Case A · reproduction")),
        Object.keys(MODEL).map((m) => el("button", { class: "btn btn-secondary btn-sm", type: "button", "aria-pressed": String(m === model), onclick: () => { model = m; draw(); } }, m === "independent" ? "Independent refusals" : "Same-ship refusals"))),
      el("p", { class: "t-small t-muted" }, `${MODEL[model]}. Default view: Case B, independent, 30%. The default shows the trade-off; 30% is not an estimate of any real carrier's behaviour.`),
      el("div", { class: "dial-ctl" }, el("p", { class: "dial-lab" }, "If this share of diversion requests is refused: ", el("strong", { class: "t-mono" }, fmt.pct0(p.q))),
        el("div", { class: "dial-btns", role: "group", "aria-label": "Share of diversion requests refused" }, qs.map((q, i) => el("button", { class: "btn btn-secondary btn-sm", type: "button", "aria-pressed": String(i === qi), "data-i": i, onclick: () => { qi = i; draw(); root.querySelector(`[data-i="${i}"]`).focus(); } }, `${Math.round(q * 100)}%`))),
        el("p", { class: "t-small t-muted" }, "Only these eleven tested points exist. Nothing is drawn or estimated between them.")),
      el("div", { class: `dial-out ${meaningful ? "is-yes" : "is-no"}`, "aria-live": "polite" },
        el("p", { class: "dial-verdict" }, LABEL[p.label]),
        el("p", { class: "dial-nums" }, `Best simple rule at this refusal rate: ${rule}, average modelled cost AED ${fmt.int(A.mean)}. The optimiser that knows the refusal rate: AED ${fmt.int(O.mean)}. That is AED ${fmt.int(Math.abs(d.diff_mean))} ${d.diff_mean < 0 ? "lower" : "higher"} (${fmt.pct(Math.abs(p.rel_advantage))} of the rule's cost).`),
        el("p", { class: "t-small" }, `The simulation's own margin of error runs from ${fmt.signed(d.ci_low)} to ${fmt.signed(d.ci_high)} AED. It reflects sampling wobble, not real-world uncertainty.`),
        el("details", { class: "research" }, el("summary", {}, "How this was calculated"), el("p", { class: "t-small" }, `Paired difference ${fmt.signed(d.diff_mean)} ± ${fmt.int(d.ci95_half)} AED (95% confidence interval), the optimiser being cheaper in ${fmt.pct0(d.p_better)} of futures. Best rule: ${best}. Optimiser: refusal-aware stochastic MIP assuming ${fmt.pct0(p.q)} refusal.`)),
        el("p", { class: "t-small" }, `Optimiser plan: diverts ${p.P5r.diverted}; air freight ${airText(p.P5r.air)}. ${rule} diverts and flies what its rule says, because it does not know the refusal rate.`)),
      dotplot(pts, qi),
      el("ul", { class: "caveats" },
        el("li", {}, "Fairness note: the optimiser is told the refusal rate; the two simple rules are not, and a simple rule that is told was not tested."),
        el("li", {}, "At high refusal rates much of the optimiser's edge is extra air freight."),
        el("li", {}, `"Meaningful" means the confidence interval excludes zero and the advantage is at least ${Math.round(mat * 100)}% of the rule's cost. It is not a general quality verdict.`),
        cid === "B" ? el("li", {}, "Case B's best diversion pair is a near-tie that flips with the penalty scale and sampling seed; no single pair is uniquely best.") : ""));
  };
  function dotplot(pts, sel) {
    const W = 640, H = 250, m = { l: 56, r: 12, t: 14, b: 52 };
    const lo = Math.min(...pts.map((p) => p.paired_P5r_vs_best.ci_low), ...pts.map((p) => -mat * p.eval[p.best_heuristic].mean)) * 1.1;
    const hi = Math.max(...pts.map((p) => p.paired_P5r_vs_best.ci_high), ...pts.map((p) => mat * p.eval[p.best_heuristic].mean), 0) * 1.1;
    const x = (i) => m.l + (i / (pts.length - 1)) * (W - m.l - m.r), y = (v) => m.t + (hi - v) / (hi - lo) * (H - m.t - m.b);
    let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Optimiser that knows the refusal rate, minus best rule, by tested refusal rate, with 95% intervals and the 2% materiality band. Negative means the optimiser is cheaper."><title>Optimiser minus best rule at each tested refusal rate</title>`;
    s += `<polygon points="${pts.map((p, i) => `${x(i)},${y(mat * p.eval[p.best_heuristic].mean)}`).join(" ")} ${[...pts].reverse().map((p, i) => `${x(pts.length - 1 - i)},${y(-mat * p.eval[p.best_heuristic].mean)}`).join(" ")}" fill="#9FB9C6" fill-opacity=".35"/>`;
    s += `<line x1="${m.l}" x2="${W - m.r}" y1="${y(0)}" y2="${y(0)}" stroke="#123746" stroke-width="1.5"/>`;
    pts.forEach((p, i) => {
      const d = p.paired_P5r_vs_best, on = i === sel, yes = p.label === "optimiser_material";
      s += `<line x1="${x(i)}" x2="${x(i)}" y1="${y(d.ci_low)}" y2="${y(d.ci_high)}" stroke="#123746" stroke-width="${on ? 2.5 : 1.2}"/>`;
      s += `<circle cx="${x(i)}" cy="${y(d.diff_mean)}" r="${on ? 8 : 5}" fill="${yes ? C.highlight : C.surface}" stroke="#123746" stroke-width="${on ? 2.5 : 1.5}"/>`;
      s += `<text x="${x(i)}" y="${H - 34}" text-anchor="middle" class="chart-label">${Math.round(p.q * 100)}%</text>`;
    });
    s += `<text x="${m.l - 6}" y="${y(0) + 4}" text-anchor="end" class="chart-label">0</text><text x="${m.l - 6}" y="${m.t + 10}" text-anchor="end" class="chart-label">${fmt.signed(hi)}</text><text x="${m.l - 6}" y="${H - m.b}" text-anchor="end" class="chart-label">${fmt.signed(lo)}</text>`;
    s += `<text x="${(m.l + W - m.r) / 2}" y="${H - 8}" text-anchor="middle" class="chart-label">Share of diversion requests refused (tested points only)</text></svg>`;
    return el("figure", { class: "dial-plot" }, el("div", { html: s }),
      el("figcaption", { class: "t-small" }, "Each dot: optimiser minus best rule, AED (below zero = optimiser cheaper), with its 95% interval. Orange dot = meaningful advantage; white = no meaningful difference established. Shaded band = ±2% of the rule's cost. Points are not monotone, and that is shown as it is."));
  }
  draw();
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
    el("p", { class: "t-small t-muted" }, "Case A, average-cost optimiser, each state a separate re-optimised experiment. It does not prove that flying stock only makes sense when it replaces an order. Partial replacement, backlog charges and Case B are in the full results."));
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
  const tests = [["i", "Is it cheaper than the better rule, by a margin that matters?"], ["ii", "Is its worst-5% cost no worse than 5% above the rule's?"], ["iii", "Does every product keep a decent service level?"], ["iv", "Does that hold in at least 3 of 4 stress tests?"]];
  const b = A.cases.B.primary;
  root.replaceChildren(
    el("p", { class: "verdict-big" }, el("span", { class: "t-mono" }, `${pass} of ${n}`), " primary policy, case and protocol evaluations passed all four tests."),
    el("p", {}, "The tests were fixed before any result was computed. Each optimiser variant was tried in both cases under both versions of the protocol."),
    el("ol", { class: "verdict-tests" }, tests.map(([k, q]) => el("li", {}, el("span", {}, q), el("strong", { class: "t-mono" }, `${count(k)} of ${v2.length}`), el("span", { class: "t-small t-muted" }, "revised-protocol evaluations passing")))),
    el("p", { class: "t-small" }, `Closest calls, with no criterion that ranks them: Case B's optimiser that is told the refusal rate passes 3 of 4 revised tests but holds in only ${b["P5r(0.3,independent)"].v2.iv.n_hold} of 4 stress tests (${b["P5r(0.3,independent)"].v2.iv.required} needed). Case B's average-cost optimiser also passes 3 of 4 (it holds in ${b.P5.v2.iv.n_hold}).`),
    el("p", { class: "t-small" }, "Service nuance: the 70% adhesive floor in Case A is reachable (a service-first plan reaches 77.9%), but none of the tested cost or risk optimisers reached it, and the service-first plan costs more. It was not run through the full test."),
    el("h4", {}, "A planner's checklist before recommending any plan"),
    el("ul", { class: "checklist" }, ["Check current stock and what each box really contains.", "Check whether the carrier will actually accept a change of destination, and on what terms.", "Check truck, port and handling capacity.", "Get real quotes, not the assumed ones used here.", "Test demand and arrival assumptions against your own data.", "Decide the service level each product needs.", "Look at the worst-5% cost, not only the average.", "Write down every assumption; none of this has been validated with practitioners."].map((t) => el("li", {}, t))));
}

// ---------------- "Cheaper doesn't always mean safer" ----------------
function safer(R) {
  const root = $("#safer-chart");
  if (!root) return;
  const P = R.cases.B.policies, a = P.P2, b = P.P5;
  const rows = [
    ["On average", "mean", "Average modelled 8-week cost"],
    ["When things go badly", "cvar95", "Average of the worst 5% of simulated futures"],
  ];
  const max = Math.max(...rows.flatMap(([, k]) => [a[k], b[k]]));
  const groups = rows.map(([title, k, sub]) => {
    const diff = b[k] - a[k], cheaper = diff < 0;
    const bar = (name, v, cls) => el("div", { class: `sf-row ${cls}` }, el("span", { class: "sf-name" }, name),
      el("span", { class: "sf-track", role: "img", "aria-label": `${name}: AED ${fmt.int(v)}` }, el("i", { style: `width:${v / max * 100}%` })), el("span", { class: "sf-v t-num" }, fmt.int(v)));
    return el("div", { class: "sf-group" }, el("h4", {}, title), el("p", { class: "t-small t-muted" }, sub),
      bar("Days-of-cover rule", a[k], "is-a"), bar("Average-cost optimiser", b[k], "is-b"),
      el("p", { class: `sf-call ${cheaper ? "is-good" : "is-bad"}` }, el("strong", { class: "t-num" }, `AED ${fmt.int(Math.abs(diff))}`), cheaper ? " cheaper" : " more expensive", ` for the optimiser`));
  });
  root.replaceChildren(el("div", { class: "sf-grid" }, groups),
    el("p", { class: "sf-take" }, el("strong", {}, "The commercial takeaway: "), `the optimiser's modelled cost is ${fmt.aed(a.mean - b.mean)} lower on average, but in the worst 5% of outcomes it is ${fmt.aed(b.cvar95 - a.cvar95)} higher. If a bad outcome would hurt the business badly, the cheaper-on-average plan is not automatically the safer one.`));
}
