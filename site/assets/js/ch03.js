// 03 Response Lab. All values SIMULATED, read from site/data/model/*.json.
import { C } from "./charts.js";
import { d3, load, $, el, fmt, prov, table, registerCsv, toggleGroup, skuNames } from "./util.js";

const LABEL_TEXT = { optimiser_material: "Optimiser materially cheaper", no_material_difference: "No material difference", heuristic_better: "Rule materially cheaper" };
const REFUSAL_TEXT = { independent: "Independent refusals", correlated: "Correlated (vessel-level) refusals" };

const plainTerms = (t) => String(t).replace(/CVaR9[05]/g, (m) => (m.endsWith("90") ? "worst-10% cost" : "worst-5% cost")).replace(/\bq ?= ?/g, "refusal rate ");

export async function initCh03() {
  const [rb, fr, acc, econ, pol, names] = await Promise.all([
    load("model/results_base.json"), load("model/frontier.json"), load("model/acceptance.json"),
    load("model/economics.json"), load("model/policies.json"), skuNames(),
  ]);
  const polMeta = (c) => Object.fromEntries(pol.data.cases[c].map((p) => [p.id, p]));

  // ---------- how the claim changed (first comparison shown only as the superseded step) ----------
  const RA = rb.data.cases.A.policies;
  $("#claim-history").replaceChildren(
    el("strong", {}, "How the claim changed: "),
    `${fmt.pct(-RA.P5.paired.P2.diff_mean / RA.P2.mean)} cheaper than the planner's rule (first comparison, superseded) → `,
    `${fmt.pct(acc.data.cases.A.primary.P5.v2.i.rel_adv)} against a stronger rule → an advantage that depends on carrier refusals (below). Check scenario, `, prov("SIMULATED"),
  );

  // ---------- intervention point ----------
  const choiceIds = ["P0", "P2", "P2+", "P5", "P5r(0.3,independent)"];
  const B = rb.data.cases.B.policies, metaB = polMeta("B");
  const q03 = fr.data.cases.B.models.independent.points.find((p) => Math.abs(p.q - 0.3) < 1e-9);
  const evalKey = { P2: "P2", "P2+": "P2+", P5: "P5", "P5r(0.3,independent)": "P5r" };
  const group = $("#choices");
  const out = $("#choice-out");
  const choose = (id, btn) => {
    group.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
    const r = B[id], m = metaB[id];
    const refused = evalKey[id] && q03 ? q03.eval[evalKey[id]] : null;
    out.replaceChildren(
      el("p", { class: "sim-ribbon" }, "Simulated scenario — not observed data"),
      el("h4", {}, m.label),
      el("p", { class: "t-small" }, plainTerms(m.description)),
      el("dl", {},
        el("dt", {}, "Containers diverted"), el("dd", {}, m.diverted.length ? m.diverted.join(", ") : "none"),
        el("dt", {}, "Air freight (units)"), el("dd", {}, Object.keys(m.air).length ? Object.entries(m.air).map(([k, v]) => `${names[k] || k} ${fmt.int(v)}`).join(", ") : "none"),
        el("dt", {}, "Average modelled 8-week cost, all requests accepted"), el("dd", {}, fmt.aed(r.mean)),
        el("dt", {}, "Worst-5% eight-week cost (average of the most expensive 5% of futures)"), el("dd", {}, fmt.aed(r.cvar95)),
        el("dt", {}, `Average modelled 8-week cost, ${fmt.pct0(q03?.q)} of requests refused`), el("dd", {}, refused ? fmt.aed(refused.mean) : "not evaluated"),
        el("dt", {}, "Demand served"), el("dd", {}, fmt.pct(r.fill)),
      ),
      el("p", { class: "source-line" }, `Main scenario · results_base.json (N=${fmt.int(rb.data.scenario_set.N)} futures) · frontier.json at ${fmt.pct0(q03?.q)} refusal · `, prov("SIMULATED")),
    );
  };
  group.replaceChildren(...choiceIds.map((id) => {
    const b = el("button", { class: "btn btn-secondary", type: "button", "aria-pressed": "false" }, `${id.replace(",independent", "")} · ${metaB[id].label}`);
    b.addEventListener("click", () => choose(id, b));
    return b;
  }));
  choose("P2", group.querySelector("button:nth-child(2)"));

  // ---------- case-dependent charts ----------
  let caseId = toggleGroup($("#fig-frontier"), "case", (v) => { caseId = v; drawCase(); });
  const drawCase = () => {
    frontier(fr.data, caseId);
    scatter(rb.data.cases[caseId], polMeta(caseId), caseId);
    paired(rb.data.cases[caseId], caseId);
    fill(rb.data.cases[caseId], names, caseId);
    policyKey(pol.data.cases[caseId], caseId);
  };
  drawCase();
  document.addEventListener("atc:resize", drawCase);

  acceptance(acc.data);
  let econCase = toggleGroup($("#econ-lead").parentElement, "econ", (v) => { econCase = v; economics(econ.data, econCase, names); });
  economics(econ.data, econCase, names);
}

// ---------------------------------------------------------------- Refusal Frontier
function frontier(F, caseId) {
  const box = $("#frontier");
  box.replaceChildren();
  const models = F.cases[caseId].models;
  const all = Object.values(models).flatMap((m) => m.points.flatMap((p) => [p.paired_P5r_vs_best.ci_low, p.paired_P5r_vs_best.ci_high,
    -F.materiality * p.eval[p.best_heuristic].mean, F.materiality * p.eval[p.best_heuristic].mean]));
  const yDom = d3.extent([...all, 0]);
  const csv = [];
  const tableRows = [];
  for (const [model, M] of Object.entries(models)) {
    const pts = M.points;
    const wrap = el("div", { class: "frontier-panel", tabindex: "0", role: "group", "aria-label": `${REFUSAL_TEXT[model]}, ${caseId === "B" ? "Main scenario" : "Check scenario"}. Use left and right arrow keys to step through refusal probability.` },
      el("h4", {}, REFUSAL_TEXT[model]));
    box.append(wrap);
    const w = Math.max(300, wrap.clientWidth || 520), h = Math.round(Math.min(340, Math.max(260, w * 0.62))), m = { t: 16, r: 14, b: 40, l: 78 };
    const x = d3.scaleLinear().domain([0, 1]).range([m.l, w - m.r]);
    const y = d3.scaleLinear().domain(yDom).nice().range([h - m.b, m.t]);
    const svg = d3.select(wrap).append("svg").attr("viewBox", `0 0 ${w} ${h}`).attr("role", "img")
      .attr("aria-label", `Refusal frontier, ${model} refusals, ${caseId === "B" ? "Main scenario" : "Check scenario"}: ${pts.map((p) => `refusal ${fmt.pct0(p.q)}: ${fmt.signed(p.paired_P5r_vs_best.diff_mean)} AED`).join("; ")}.`);
    svg.append("rect").attr("class", "panel-bg").attr("x", m.l).attr("y", m.t).attr("width", w - m.l - m.r).attr("height", h - m.t - m.b);
    // regions by label
    const step = pts.length > 1 ? pts[1].q - pts[0].q : 0.1;
    pts.forEach((p) => {
      const x0 = x(Math.max(0, p.q - step / 2)), x1 = x(Math.min(1, p.q + step / 2));
      if (p.label === "optimiser_material") {
        svg.append("rect").attr("x", x0).attr("y", m.t).attr("width", x1 - x0).attr("height", h - m.t - m.b).attr("fill", C.mist).attr("fill-opacity", 0.35);
        svg.append("rect").attr("x", x0).attr("y", m.t).attr("width", x1 - x0).attr("height", h - m.t - m.b).attr("fill", "url(#atc-hatch)");
      } else if (p.label === "heuristic_better") {
        svg.append("rect").attr("x", x0).attr("y", m.t).attr("width", x1 - x0).attr("height", h - m.t - m.b).attr("fill", "url(#atc-dots)");
      }
    });
    // materiality band ±2% of best heuristic mean
    const band = d3.area().x((p) => x(p.q)).y0((p) => y(-F.materiality * p.eval[p.best_heuristic].mean)).y1((p) => y(F.materiality * p.eval[p.best_heuristic].mean));
    svg.append("path").datum(pts).attr("d", band).attr("fill", C.ground).attr("fill-opacity", 0.85).attr("stroke", C.navy).attr("stroke-width", 0.75).attr("stroke-dasharray", "1 3");
    // CI band
    const ci = d3.area().x((p) => x(p.q)).y0((p) => y(p.paired_P5r_vs_best.ci_low)).y1((p) => y(p.paired_P5r_vs_best.ci_high));
    svg.append("path").datum(pts).attr("d", ci).attr("fill", "url(#atc-simulated-fill)").attr("stroke", C.navy).attr("stroke-width", 1);
    // zero line
    svg.append("line").attr("x1", m.l).attr("x2", w - m.r).attr("y1", y(0)).attr("y2", y(0)).attr("stroke", C.navy).attr("stroke-width", 1.5);
    // mean line
    const line = d3.line().x((p) => x(p.q)).y((p) => y(p.paired_P5r_vs_best.diff_mean));
    svg.append("path").datum(pts).attr("d", line).attr("fill", "none").attr("stroke", C.navy).attr("stroke-width", 2).attr("stroke-dasharray", "6 4");
    // markers: shape by label (circle = material, square = no material difference, triangle = rule better)
    pts.forEach((p) => {
      const cx = x(p.q), cy = y(p.paired_P5r_vs_best.diff_mean);
      if (p.label === "optimiser_material") svg.append("circle").attr("cx", cx).attr("cy", cy).attr("r", 4).attr("fill", C.navy);
      else if (p.label === "no_material_difference") svg.append("rect").attr("x", cx - 4).attr("y", cy - 4).attr("width", 8).attr("height", 8).attr("fill", C.surface).attr("stroke", C.navy).attr("stroke-width", 1.5);
      else svg.append("path").attr("d", d3.symbol(d3.symbolTriangle, 70)()).attr("transform", `translate(${cx},${cy})`).attr("fill", C.surface).attr("stroke", C.navy);
    });
    // q*
    if (M.q_star_interp != null) {
      const qx = x(M.q_star_interp);
      svg.append("line").attr("x1", qx).attr("x2", qx).attr("y1", m.t).attr("y2", h - m.b).attr("stroke", C.navy).attr("stroke-width", 1);
      svg.append("text").attr("class", "chart-label-burnt halo").attr("x", qx + 4).attr("y", h - m.b - 8).text(`q* ≈ ${M.q_star_interp.toFixed(2)}`);
    }
    // region labels (mono caps, inside)
    svg.append("text").attr("class", "chart-label-mono halo").attr("x", m.l + 6).attr("y", y(0) + 14).text("↓ optimiser cheaper");
    svg.append("text").attr("class", "chart-label-mono halo").attr("x", m.l + 6).attr("y", y(0) - 6).text(`dotted band: ±${fmt.pct0(F.materiality)} materiality`);
    // axes
    svg.append("g").attr("class", "axis").attr("transform", `translate(0,${h - m.b})`).call(d3.axisBottom(x).ticks(w < 460 ? 5 : 10).tickFormat((d) => `${Math.round(d * 100)}%`).tickSizeOuter(0));
    svg.append("g").attr("class", "axis").attr("transform", `translate(${m.l},0)`).call(d3.axisLeft(y).ticks(6).tickFormat((d) => fmt.signed(d)).tickSizeOuter(0));
    svg.append("text").attr("class", "chart-label").attr("x", (m.l + w - m.r) / 2).attr("y", h - 6).attr("text-anchor", "middle").text("Probability a diversion request is refused (q)");
    svg.append("text").attr("class", "chart-label").attr("transform", `translate(12,${(m.t + h - m.b) / 2}) rotate(-90)`).attr("text-anchor", "middle").text("AED, P5r(q) − best rule");
    // selected marker + keyboard stepping
    const sel = svg.append("circle").attr("r", 7).attr("fill", C.highlight).attr("stroke", C.navy).attr("stroke-width", 1.5);
    let qi = Math.min(3, pts.length - 1);
    const show = (i) => {
      qi = i;
      const p = pts[i];
      sel.attr("cx", x(p.q)).attr("cy", y(p.paired_P5r_vs_best.diff_mean));
      $("#frontier-readout").textContent = `${REFUSAL_TEXT[model]}, ${caseId === "B" ? "Main scenario" : "Check scenario"}, refusal rate ${fmt.pct0(p.q)}: optimiser told the rate ${fmt.signed(p.paired_P5r_vs_best.diff_mean)} AED vs best rule ${p.best_heuristic} (95% CI ${fmt.signed(p.paired_P5r_vs_best.ci_low)} to ${fmt.signed(p.paired_P5r_vs_best.ci_high)}; ${fmt.pct(p.rel_advantage)} of its cost). ${LABEL_TEXT[p.label]}. P5r diverts ${p.P5r.diverted || "none"}, air ${Object.entries(p.P5r.air).map(([k, v]) => `${k} ${v}`).join(" / ")}.`;
    };
    if (model === "independent") show(qi); else sel.attr("cx", -99);
    wrap.addEventListener("keydown", (e) => {
      if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
      e.preventDefault();
      show(Math.max(0, Math.min(pts.length - 1, qi + (e.key === "ArrowRight" ? 1 : -1))));
    });
    wrap.addEventListener("focus", () => show(qi));
    svg.on("pointermove", (ev) => {
      const [px] = d3.pointer(ev);
      const i = d3.minIndex(pts, (p) => Math.abs(x(p.q) - px));
      if (i !== qi) show(i);
    });
    for (const p of pts) {
      const d = p.paired_P5r_vs_best;
      tableRows.push({ model, ...p, d });
      csv.push([caseId, model, p.q, p.best_heuristic, d.diff_mean, d.ci_low, d.ci_high, p.rel_advantage, p.label, p.P5r.diverted, p.P5r.air.A_drill ?? "", p.P5r.air.C_LED ?? ""]);
    }
  }
  table($("#frontier-table"), [
    { label: "Refusal model", render: (r) => r.model },
    { label: "q", num: true, render: (r) => fmt.pct0(r.q) },
    { label: "Best rule", render: (r) => r.best_heuristic },
    { label: "P5r − rule (AED)", num: true, render: (r) => fmt.signed(r.d.diff_mean) },
    { label: "95% CI", num: true, render: (r) => `${fmt.signed(r.d.ci_low)} to ${fmt.signed(r.d.ci_high)}` },
    { label: "Advantage", num: true, render: (r) => fmt.pct(r.rel_advantage) },
    { label: "Label", render: (r) => LABEL_TEXT[r.label] },
    { label: "P5r diverts", render: (r) => r.P5r.diverted || "none" },
  ], tableRows, `${caseId === "B" ? "Main scenario" : "Check scenario"} · break-even refusal rate (interpolated): independent ${models.independent.q_star_interp ?? "none"}, correlated ${models.correlated.q_star_interp ?? "none"}`);
  registerCsv("frontier", ["case", "refusal_model", "q", "best_rule", "diff_mean_aed", "ci_low", "ci_high", "rel_advantage", "label", "p5r_diverted", "p5r_air_drill", "p5r_air_led"], csv);
}

// ---------------------------------------------------------------- scatter
function scatter(C, meta, caseId) {
  const box = $("#scatter");
  box.replaceChildren();
  const ids = C.order.filter((id) => id !== "P0");
  const P = C.policies;
  const w = Math.max(300, box.clientWidth || 720), narrow = w < 560;
  const h = narrow ? 340 : 380, m = { t: narrow ? 52 : 16, r: narrow ? 16 : 150, b: 44, l: 80 };
  const x = d3.scaleLinear().domain(d3.extent(ids, (id) => P[id].mean)).nice().range([m.l, w - m.r]);
  const y = d3.scaleLinear().domain(d3.extent(ids, (id) => P[id].cvar95)).nice().range([h - m.b, m.t]);
  const svg = d3.select(box).append("svg").attr("viewBox", `0 0 ${w} ${h}`).attr("role", "img")
    .attr("aria-label", `${caseId === "B" ? "Main scenario" : "Check scenario"}: average modelled cost against worst-5% cost (average of the worst 5% of eight-week totals) for ${ids.length} policies. ${ids.map((id) => `${id} ${fmt.int(P[id].mean)} / ${fmt.int(P[id].cvar95)}`).join("; ")}.`);
  svg.append("rect").attr("class", "panel-bg").attr("x", m.l).attr("y", m.t).attr("width", w - m.l - m.r).attr("height", h - m.t - m.b);
  svg.append("g").attr("class", "grid-line").attr("transform", `translate(${m.l},0)`).call(d3.axisLeft(y).ticks(5).tickSize(-(w - m.l - m.r)).tickFormat(""));
  // place labels with simple collision avoidance
  const pts = ids.map((id) => ({ id, cx: x(P[id].mean), cy: y(P[id].cvar95), fam: meta[id].family }));
  const placed = [];
  pts.sort((a, b) => a.cy - b.cy).forEach((p) => {
    let ly = p.cy + 4;
    while (placed.some((q) => Math.abs(q.ly - ly) < 13 && Math.abs(q.cx - p.cx) < 110)) ly += 13;
    placed.push({ ...p, ly });
  });
  for (const p of placed) {
    const isRule = p.fam === "rule";
    if (isRule) svg.append("rect").attr("x", p.cx - 5).attr("y", p.cy - 5).attr("width", 10).attr("height", 10).attr("fill", C.surface).attr("stroke", C.navy).attr("stroke-width", 1.5);
    else svg.append("circle").attr("cx", p.cx).attr("cy", p.cy).attr("r", 5).attr("fill", p.id === "P5r(0.3,independent)" ? C.highlight : C.navy).attr("stroke", C.navy);
    if (Math.abs(p.ly - 4 - p.cy) > 2) svg.append("line").attr("x1", p.cx + 6).attr("x2", p.cx + 10).attr("y1", p.cy).attr("y2", p.ly - 4).attr("stroke", C.muted);
    const flip = p.cx > w - m.r - 90;
    svg.append("text").attr("class", `${p.id === "P5r(0.3,independent)" ? "chart-label-burnt" : "chart-label-mono"} halo`).attr("x", flip ? p.cx - 10 : p.cx + 10).attr("y", p.ly).attr("text-anchor", flip ? "end" : "start").text(p.id.replace(",independent", ",ind").replace(",correlated", ",cor"));
  }
  svg.append("g").attr("class", "axis").attr("transform", `translate(0,${h - m.b})`).call(d3.axisBottom(x).ticks(narrow ? 3 : 6).tickFormat(fmt.int).tickSizeOuter(0));
  svg.append("g").attr("class", "axis").attr("transform", `translate(${m.l},0)`).call(d3.axisLeft(y).ticks(5).tickFormat(fmt.int).tickSizeOuter(0));
  svg.append("text").attr("class", "chart-label").attr("x", (m.l + w - m.r) / 2).attr("y", h - 6).attr("text-anchor", "middle").text("Average modelled 8-week cost, AED");
  svg.append("text").attr("class", "chart-label").attr("transform", `translate(12,${(m.t + h - m.b) / 2}) rotate(-90)`).attr("text-anchor", "middle").text("Worst-5% average of 8-week totals, AED");
  const kx = narrow ? m.l : w - m.r + 12, ky = narrow ? 12 : m.t + 12;
  const keyLines = narrow ? ["□ planner rule   ● optimiser", `P0 off scale: mean ${fmt.int(P.P0.mean)}`]
    : ["□ planner rule", "● optimiser", "", "P0 off scale:", `mean ${fmt.int(P.P0.mean)}`];
  keyLines.forEach((t, i) => svg.append("text").attr("class", "chart-label-mono").attr("x", kx).attr("y", ky + i * 16).text(t));

  const rows = C.order.map((id) => ({ id, ...P[id] }));
  table($("#policy-table"), [
    { label: "Policy", render: (r) => r.id },
    { label: "Mean modelled cost", num: true, render: (r) => fmt.int(r.mean) },
    { label: "Worst-5% cost", num: true, render: (r) => fmt.int(r.cvar95) },
    { label: "Fill", num: true, render: (r) => fmt.pct(r.fill) },
    { label: "vs P2 (95% CI)", num: true, render: (r) => `${fmt.signed(r.paired.P2.diff_mean)} ± ${fmt.int(r.paired.P2.ci95_half)}` },
    { label: "Cheaper than P2 in", num: true, render: (r) => fmt.pct(r.paired.P2.p_better) },
  ], rows, `${caseId === "B" ? "Main scenario" : "Check scenario"}, base set (correlated delays, every request accepted)`);
  registerCsv("policies", ["case", "policy", "mean", "cvar95", "fill", "diff_vs_p2", "ci95_half", "p_better"], rows.map((r) => [caseId, r.id, r.mean, r.cvar95, r.fill, r.paired.P2.diff_mean, r.paired.P2.ci95_half, r.paired.P2.p_better]));
}

// ---------------------------------------------------------------- paired diffs vs P2
function paired(C, caseId) {
  const box = $("#paired");
  box.replaceChildren();
  const ids = C.order.filter((id) => id !== "P0" && id !== "P2");
  const P = C.policies;
  const w = Math.max(300, box.clientWidth || 640), narrow = w < 520;
  const rowH = 30, m = { t: 10, r: narrow ? 44 : 110, b: 34, l: narrow ? 96 : 150 };
  const h = m.t + m.b + rowH * ids.length;
  const vals = ids.flatMap((id) => [P[id].paired.P2.ci_low, P[id].paired.P2.ci_high, 0]);
  const x = d3.scaleLinear().domain(d3.extent(vals)).nice().range([m.l, w - m.r]);
  const svg = d3.select(box).append("svg").attr("viewBox", `0 0 ${w} ${h}`).attr("role", "img")
    .attr("aria-label", `${caseId === "B" ? "Main scenario" : "Check scenario"}: paired cost difference against P2. ${ids.map((id) => `${id} ${fmt.signed(P[id].paired.P2.diff_mean)} AED`).join("; ")}.`);
  svg.append("rect").attr("class", "panel-bg").attr("x", m.l).attr("y", m.t).attr("width", w - m.l - m.r).attr("height", h - m.t - m.b);
  svg.append("line").attr("x1", x(0)).attr("x2", x(0)).attr("y1", m.t).attr("y2", h - m.b).attr("stroke", C.navy).attr("stroke-width", 1.5);
  ids.forEach((id, i) => {
    const d = P[id].paired.P2, cy = m.t + rowH * (i + 0.5);
    svg.append("text").attr("class", "chart-label").attr("x", m.l - 8).attr("y", cy + 4).attr("text-anchor", "end").text(id.replace(",independent", ", ind.").replace(",correlated", ", corr."));
    svg.append("line").attr("x1", x(d.ci_low)).attr("x2", x(d.ci_high)).attr("y1", cy).attr("y2", cy).attr("stroke", C.navy).attr("stroke-width", 2);
    svg.append("circle").attr("cx", x(d.diff_mean)).attr("cy", cy).attr("r", 4.5).attr("fill", id === "P5r(0.3,independent)" ? C.highlight : C.navy).attr("stroke", C.navy);
    svg.append("text").attr("class", "chart-label-mono").attr("x", w - m.r + 8).attr("y", cy + 4).text(narrow ? fmt.pct0(d.p_better) : `${fmt.pct0(d.p_better)} of futures`);
  });
  svg.append("g").attr("class", "axis").attr("transform", `translate(0,${h - m.b})`).call(d3.axisBottom(x).ticks(narrow ? 3 : 6).tickFormat(fmt.signed).tickSizeOuter(0));
  svg.append("text").attr("class", "chart-label").attr("x", (m.l + w - m.r) / 2).attr("y", h - 4).attr("text-anchor", "middle").text(narrow ? `AED vs P2 · right: % of futures cheaper` : `AED vs P2 (${caseId === "B" ? "Main scenario" : "Check scenario"}) · right column: share of futures cheaper than P2`);
}

// ---------------------------------------------------------------- fill by SKU
function fill(C, names, caseId) {
  const box = $("#fill");
  const ids = ["P2", "P2+", "P5", "P6", "P5r(0.3,independent)"].filter((id) => C.policies[id]);
  const skus = Object.keys(C.policies.P2.fill_by_sku);
  const t = el("table", { class: "data-table" });
  table(t, [
    { label: "Policy", render: (r) => r.replace(",independent", ", ind.") },
    ...skus.map((s) => ({ label: names[s] || s, num: true, render: (r) => fmt.pct0(C.policies[r].fill_by_sku[s]) })),
  ], ids, `${caseId === "B" ? "Main scenario" : "Check scenario"}`);
  box.replaceChildren(el("div", { class: "table-scroll", tabindex: "0", role: "region", "aria-label": "Fill rate by product" }, t));
}

function policyKey(list, caseId) {
  $("#policy-key").replaceChildren(
    el("h3", {}, "The policies"),
    el("dl", { class: "criteria" }, list.filter((p) => p.id !== "P5r(0.3,correlated)").map((p) => el("div", {}, el("dt", {}, p.id.replace(",independent", ",ind")), el("dd", {}, plainTerms(`${p.label}. ${p.description}`))))),
    el("p", { class: "source-line" }, `policies.json · ${caseId === "B" ? "Main scenario" : "Check scenario"}`),
  );
}

// ---------------------------------------------------------------- acceptance
function crit(c, key, v) {
  if (!c) return "—";
  const word = el("span", { class: c.passed ? "pass" : "fail" }, c.passed ? "Pass" : "Fail");
  let n = "";
  if (key === "i") n = c.rel_adv != null ? `adv. ${fmt.pct(c.rel_adv)}` : `${fmt.signed(c.diff_mean)} vs ${fmt.int(c.ref_mean)}`;
  if (key === "ii") n = `Worst-5% cost ratio ${c.ratio.toFixed(3)}`;
  if (key === "iii") {
    const skus = c.sku || c.by_sku;
    const bad = Object.entries(skus).filter(([, s]) => !s.ok).map(([k, s]) => `${k.split("_")[1]} ${fmt.pct0(s.fill ?? s.policy)}`);
    n = bad.length ? bad.join(", ") : "all SKUs ok";
  }
  if (key === "iv") n = `${c.n_hold}/${Object.keys(c.holds).length} stresses (need ${c.required})`;
  return [word, el("span", { class: "cell-num" }, n)];
}

function acceptance(A) {
  const rows = [];
  for (const [cid, c] of Object.entries(A.cases)) for (const [pid, p] of Object.entries(c.primary)) rows.push({ cid, pid, p });
  const nPass = rows.reduce((s, r) => s + (r.p.v1.passed ? 1 : 0) + (r.p.v2.passed ? 1 : 0), 0);
  $("#acceptance-summary").replaceChildren(
    el("strong", {}, `${rows.length * 2 - nPass} of ${rows.length * 2}`),
    " primary cells fail. ", nPass ? `${nPass} pass.` : "No optimiser passes, in either case, under either version of the test. That is the result, and it is reported as such.",
  );
  const verdict = (v) => el("span", { class: v.passed ? "pass" : "fail" }, v.passed ? "Pass" : "Fail");
  table($("#acceptance"), [
    { label: "Case · policy", render: (r) => `${r.cid} · ${r.pid.replace(",independent", ", ind.")}` },
    ...["i", "ii", "iii", "iv"].map((k) => ({ label: `v1 (${k})`, render: (r) => crit(r.p.v1[k], k, "v1") })),
    { label: "Original rules", cls: "verdict", render: (r) => verdict(r.p.v1) },
    ...["i", "ii", "iii", "iv"].map((k) => ({ label: `v2 (${k})`, render: (r) => crit(r.p.v2[k], k, "v2") })),
    { label: "Revised rules", cls: "verdict", render: (r) => verdict(r.p.v2) },
  ], rows, "Pre-registered acceptance, primary analysis (SIMULATED)");
  const defs = $("#criteria");
  defs.replaceChildren(
    el("div", {}, el("dt", {}, "Original rules"), el("dd", {}, A.criteria.v1.replace(/CVaR95/g, "worst-5% cost"))),
    el("div", {}, el("dt", {}, "Revised rules"), el("dd", {}, A.criteria.v2.replace(/CVaR95/g, "worst-5% cost"))),
    el("div", {}, el("dt", {}, "S1–S4"), el("dd", {}, Object.entries(A.stresses).map(([k, v]) => `${k} ${plainTerms(v)}`).join(" · "))),
  );
}

// ---------------------------------------------------------------- economics
function economics(E, caseId, names) {
  const rows = [];
  for (const [oid, o] of Object.entries(E.cases[caseId].optimisers)) {
    for (const [eid, list] of Object.entries(o.experiments)) for (const t of list) rows.push({ oid, eid, t, untreated: o.untreated });
  }
  const cols = [
    { label: "Optimiser", render: (r) => r.oid.replace(",independent", ", ind.") },
    { label: "Experiment", render: (r) => r.t.treatment.label },
    { label: "Air units", num: true, render: (r) => `${fmt.int(r.t.air_units_total)} (was ${fmt.int(Object.values(r.untreated.air).reduce((a, b) => a + b, 0))})` },
    { label: "Diverted", render: (r) => `${r.t.policy.diverted || "none"}${r.t.diversion_changed ? " · changed" : ""}` },
    { label: "Mean modelled cost (treated)", num: true, render: (r) => fmt.int(r.t.metrics.treated?.mean) },
    { label: "", rowHeader: false, render: () => prov("SIMULATED") },
  ];
  table($("#economics"), cols, rows.filter((r) => r.eid !== "E-E"), `${caseId === "B" ? "Main scenario" : "Check scenario"} · separate experiments E-A to E-D, each re-optimised`);
  const ee = rows.filter((r) => r.eid === "E-E");
  let det = $("#econ-ee");
  if (!det) {
    det = el("details", { class: "data-toggle", id: "econ-ee" }, el("summary", {}, ""), el("div", { class: "table-scroll", tabindex: "0", role: "region", "aria-label": "Combined treatments" }, el("table", { class: "data-table" })));
    $("#economics").parentElement.after(det);
  }
  det.querySelector("summary").textContent = `View the ${ee.length} combined treatments (E-E)`;
  table(det.querySelector("table"), cols, ee, `${caseId === "B" ? "Main scenario" : "Check scenario"} · E-E combined treatments`);
  const ea = rows.filter((r) => r.eid === "E-A");
  const zero = ea.every((r) => r.t.air_units_total === 0);
  $("#econ-lead").textContent = `The base model charges air freight by weight only. These separate experiments add costs the base model leaves out. When each air-freighted unit is also charged its purchase value (E-A), optimiser air freight ${zero ? "drops to zero" : `falls to ${ea.map((r) => fmt.int(r.t.air_units_total)).join(" and ")} units`} in ${caseId === "B" ? "Main scenario" : "Check scenario"}.`;
  $("#econ-defs").replaceChildren(...Object.entries(E.definitions).map(([k, v]) => el("div", {}, el("dt", {}, k), el("dd", {}, v))));
}
