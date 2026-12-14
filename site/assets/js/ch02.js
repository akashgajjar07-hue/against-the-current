// 02 The Domino Effect: 10 stages from domino.json, assumption drawer, Case B manifest, inventory step charts.
import { C } from "./charts.js";
import { d3, load, $, el, fmt, prov, table, openDrawer, skuNames } from "./util.js";
import { signalSeries } from "./signal.js";

const ACTION = { WAIT: "Wait", KF: "Divert to Khor Fakkan" };

export function formatValue(v, unit = "") {
  if (v == null) return "—";
  if (typeof v === "object") return Object.entries(v).map(([k, x]) => `${k}: ${typeof x === "number" ? (x < 1 && x > 0 ? fmt.pct0(x) : fmt.int(x)) : x ?? "never"}`).join(" · ");
  if (typeof v !== "number") return String(v);
  const u = unit.toLowerCase();
  if (u.includes("probability") || u.includes("rate")) return fmt.pct(v);
  if (u.startsWith("aed")) return `${v < 0 ? "−" : ""}AED ${fmt.int(Math.abs(v))}`;
  return Number.isInteger(v) ? fmt.int(v) : String(+v.toFixed(2));
}

export async function initCh02() {
  const [dom, choke, det, events, cases, rb, names, ports] = await Promise.all([
    load("model/domino.json"), load("signal/chokepoints_daily.json"), load("signal/detection.json"),
    load("evidence/events.json"), load("model/cases.json"), load("model/results_base.json"), skuNames(), load("signal/ports_daily.json"),
  ]);
  const D = dom.data;
  const signalOK = choke.meta.status === "OK" && det.meta.status === "OK";

  // Stages 1–2 are filled from the signal files (fill_from); NO DATA unless status OK.
  const filled = D.stages.map((s) => ({ ...s }));
  if (signalOK) {
    const st1 = filled[0];
    const h = signalSeries(choke, st1.fill_from.portid, "n_total").lastObserved();
    st1.value = h?.ma7 ?? null;
    st1.provenance = "DERIVED"; // a 7-day trailing mean of REAL daily counts (material transformation per IMF terms)
    st1.asOf = h?.date;
    const alert = det.data.series.find((x) => x.portid === st1.fill_from.portid)?.alerts.filter((a) => a.five_dates.event).at(-1);
    st1.inputs = [
      { name: "latest 7-day mean (Hormuz)", value: h ? +h.ma7.toFixed(1) : null, provenance: "DERIVED", source: `${choke.meta.attribution} · to ${h?.date} · ${choke.meta.transformation}` },
      ...(alert ? [{ name: "five dates of the matched alert", value: alert.five_dates, provenance: "DERIVED", source: "signal/detection.json" }] : []),
    ];
    const st2 = filled[1];
    const keys = st2.fill_from.secondary.filter.title_or_summary_contains.map((k) => k.toLowerCase());
    const adv = events.data.events.filter((e) => keys.some((k) => `${e.title} ${e.summary}`.toLowerCase().includes(k)));
    st2.value = adv.length;
    st2.inputs = adv.map((e) => ({ name: `${e.date} · ${e.title}`, value: e.confidence, provenance: "REAL", source: e.source_name, url: e.source_url }));
  }

  // Context inputs that point at a PortWatch port series: fill from ports_daily (REAL), flag low coverage.
  if (ports.meta.status === "OK") {
    for (const st of filled) for (const inp of st.inputs || []) {
      const m = /portid=(port\d+) path=series\[\]\.ma7\.(\w+)/.exec(inp.source || "");
      if (!m || inp.value != null) continue;
      const last = signalSeries(ports, m[1], m[2]).lastObserved();
      inp.value = last ? +last.ma7.toFixed(1) : null;
      inp.source = `${ports.meta.attribution} · 7-day mean to ${last?.date}${m[1] === "port561" ? " · low AIS coverage, not a measure of terminal throughput" : ""} · ${ports.meta.transformation}`;
    }
  }

  // --- rail hit targets (tabs) ---
  const hit = $("#domino-hit");
  let cur = 0;
  const tabs = filled.map((s, i) => el("button", {
    role: "tab", id: `stage-tab-${s.n}`, "aria-controls": "stage-panel", "aria-selected": String(i === 0), tabindex: i === 0 ? "0" : "-1",
    "aria-label": `Stage ${s.n}: ${s.title} (${s.provenance.toLowerCase()})`, type: "button",
    onclick: () => select(i),
  }, el("span", { class: "dm-n" }, String(s.n)), el("span", { class: "dm-t" }, s.title)));
  hit.replaceChildren(...tabs);
  hit.addEventListener("keydown", (e) => {
    if (!["ArrowRight", "ArrowLeft", "Home", "End"].includes(e.key)) return;
    e.preventDefault();
    const n = e.key === "Home" ? 0 : e.key === "End" ? tabs.length - 1 : (cur + (e.key === "ArrowRight" ? 1 : -1) + tabs.length) % tabs.length;
    select(n); tabs[n].focus();
  });

  function select(i) {
    cur = i;
    tabs.forEach((t, j) => { t.setAttribute("aria-selected", String(j === i)); t.tabIndex = j === i ? 0 : -1; });
    const s = filled[i];
    const panel = $("#stage-panel");
    panel.setAttribute("aria-labelledby", tabs[i].id);
    const isSignal = i < 2;
    const valueNode = isSignal && !signalOK
      ? el("p", { class: "no-data" }, "No data · PortWatch snapshot not available")
      : el("div", { class: "stage-value" }, el("span", { class: "t-kpi" }, formatValue(s.value, s.unit)), el("span", {}, s.unit), prov(s.provenance));
    const drawerBtn = el("button", { class: "btn btn-secondary btn-sm", type: "button", onclick: (e) => openDrawer(`Stage ${s.n} · ${s.title}`, drawerRows(s), e.currentTarget) },
      `Open assumptions (${(s.inputs || []).length})`);
    panel.replaceChildren(
      el("p", { class: "stage-num" }, `Stage ${String(s.n).padStart(2, "0")} of ${filled.length}${s.asOf ? ` · as of ${fmt.date(s.asOf)}` : ""}`),
      el("h3", {}, s.title),
      s.provenance === "SIMULATED" ? el("p", { class: "sim-ribbon" }, "Simulated scenario — not observed data") : "",
      valueNode,
      el("p", {}, s.explanation),
      el("p", { class: "stage-formula" }, s.formula_text),
      el("div", { class: "stage-nav" },
        drawerBtn,
        el("button", { class: "btn btn-secondary btn-sm", type: "button", disabled: i === 0, onclick: () => { select(i - 1); tabs[i - 1].focus(); } }, "← Previous"),
        el("button", { class: "btn btn-primary btn-sm", type: "button", disabled: i === filled.length - 1, onclick: () => { select(i + 1); tabs[i + 1].focus(); } }, "Next stage →")),
    );
  }
  select(0);

  // --- manifest ---
  const B = cases.data.cases.B;
  const rec = D.recommended, cmp = D.comparator;
  const chip = (c, pol) => {
    const r = pol.route[c.id];
    return el("span", { class: `route-chip ${r === "KF" ? "kf" : ""} ${c.decidable ? "" : "fixed"}` }, ACTION[r] || r);
  };
  table($("#manifest"), [
    { label: "ID", cls: "id", render: (c) => c.id },
    { label: "Contents", render: (c) => Object.entries(c.contents).map(([k, v]) => `${fmt.int(v)} × ${names[k] || k}`).join(", ") },
    { label: "Where it is", render: (c) => [el("span", { class: "t-mono" }, `${c.eligibility_state} `), c.state_label] },
    { label: "Options", render: (c) => (c.decidable ? c.options_allowed.map((o) => ACTION[o] || o).join(" or ") : `No decision (${ACTION[c.options_allowed[0]] || c.options_allowed[0]})`) },
    { label: `${cmp.id} rule`, render: (c) => chip(c, cmp) },
    { label: "Recommended", render: (c) => chip(c, rec) },
    { label: "Provenance", rowHeader: false, render: (c) => prov(c.provenance) },
  ], B.containers, `Main scenario containers · air freight: recommended plan ${rec.id} ${airText(rec.air, names)}; ${cmp.id} rule ${airText(cmp.air, names)}`);

  // --- inventory step charts (deterministic, plan dates) ---
  const drawInv = () => inventory($("#inventory-multiples"), rb.data.cases.B.policies, cmp.id, rec.id, names);
  drawInv();
  document.addEventListener("atc:resize", drawInv);
}

function drawerRows(s) {
  const rows = (s.inputs || []).map((inp) => el("div", { class: "drawer-row" },
    el("span", { class: "name" }, inp.name),
    el("span", { class: "val" }, formatValue(inp.value, inp.name)),
    el("span", {}, prov(inp.provenance)),
    el("span", { class: "source-line" }, inp.url ? el("a", { href: inp.url, rel: "noopener" }, inp.source) : inp.source),
  ));
  if (!rows.length) rows.push(el("p", {}, "This stage has no separate inputs; its value comes straight from the formula."));
  return [el("p", { class: "stage-formula" }, s.formula_text), ...rows];
}

function inventory(container, P, cmpId, recId, names) {
  container.replaceChildren();
  const a = P[cmpId].deterministic.trajectory, b = P[recId].deterministic.trajectory;
  for (const sku of Object.keys(a)) {
    const wrap = el("div", { class: "multiple" }, el("h4", {}, names[sku] || sku));
    container.append(wrap);
    const w = Math.max(280, wrap.clientWidth || 320), h = 210, m = { t: 12, r: 64, b: 26, l: 50 };
    const weeks = a[sku].map((_, i) => i + 1);
    const all = [...a[sku], ...b[sku], 0];
    const x = d3.scaleLinear().domain([0.5, weeks.length + 0.5]).range([m.l, w - m.r]);
    const [lo, hi] = d3.extent(all), pad = (hi - lo) * 0.1;
    const y = d3.scaleLinear().domain([lo < 0 ? lo - pad : 0, hi + pad]).nice().range([h - m.b, m.t]);
    const svg = d3.select(wrap).append("svg").attr("viewBox", `0 0 ${w} ${h}`).attr("role", "img")
      .attr("aria-label", `${names[sku] || sku}: week-by-week stock. ${cmpId}: ${a[sku].join(", ")}. ${recId}: ${b[sku].join(", ")}.`);
    svg.append("rect").attr("class", "panel-bg").attr("x", m.l).attr("y", m.t).attr("width", w - m.l - m.r).attr("height", h - m.t - m.b);
    const y0 = y(0);
    svg.append("rect").attr("x", m.l).attr("y", y0).attr("width", w - m.l - m.r).attr("height", Math.max(0, h - m.b - y0)).attr("fill", "url(#atc-dots)");
    svg.append("line").attr("x1", m.l).attr("x2", w - m.r).attr("y1", y0).attr("y2", y0).attr("stroke", C.navy).attr("stroke-width", 1.5);
    const step = d3.line().curve(d3.curveStepAfter).x((d, i) => x(i + 0.5)).y((d) => y(d));
    const ext = (arr) => [...arr, arr.at(-1)];
    svg.append("path").datum(ext(a[sku])).attr("fill", "none").attr("stroke", C.navy).attr("stroke-width", 1.5).attr("stroke-dasharray", "6 4").attr("d", step);
    svg.append("path").datum(ext(b[sku])).attr("fill", "none").attr("stroke", C.highlight).attr("stroke-width", 2.5).attr("stroke-dasharray", "6 4").attr("d", step);
    const lastA = a[sku].at(-1), lastB = b[sku].at(-1);
    const ya = y(lastA), yb = y(lastB);
    const sep = Math.abs(ya - yb) < 14 ? (ya < yb ? -7 : 7) : 0;
    svg.append("text").attr("class", "chart-label-mono").attr("x", w - m.r + 4).attr("y", ya + 4 + sep).text(cmpId);
    svg.append("text").attr("class", "chart-label-burnt").attr("x", w - m.r + 4).attr("y", yb + 4 - sep).text("Recom.");
    if (d3.min(all) < 0) svg.append("text").attr("class", "chart-label-mono halo").attr("x", m.l + 4).attr("y", h - m.b - 5).text("Below 0: orders waiting");
    svg.append("g").attr("class", "axis").attr("transform", `translate(0,${h - m.b})`).call(d3.axisBottom(x).ticks(weeks.length).tickFormat((d) => `W${d}`).tickSizeOuter(0));
    svg.append("g").attr("class", "axis").attr("transform", `translate(${m.l},0)`).call(d3.axisLeft(y).ticks(5).tickSizeOuter(0));
  }
}

function airText(air, names) {
  const parts = Object.entries(air).filter(([, v]) => v > 0).map(([k, v]) => `${fmt.int(v)} ${names[k] || k}`);
  return parts.length ? parts.join(" + ") + " units" : "none";
}
