// Port Signal (Simple layer): one large selectable chart, dated source card, and a true-scale detection timeline.
import { C, styleAxes } from "./charts.js";
import { d3, load, $, el, fmt, prov } from "./util.js";
import { signalSeries, baselineSamePeriod } from "./signal.js";

const SERIES = [
  ["chokepoints", "chokepoint6", "n_total", "Strait of Hormuz", "vessel transits per day"],
  ["chokepoints", "chokepoint4", "n_total", "Bab el-Mandeb", "vessel transits per day"],
  ["chokepoints", "chokepoint1", "n_total", "Suez Canal", "vessel transits per day"],
  ["chokepoints", "chokepoint7", "n_total", "Cape of Good Hope", "vessel transits per day"],
  ["ports", "port744", "portcalls", "Jebel Ali (Gulf side)", "port calls per day"],
  ["ports", "port2025", "portcalls", "Khalifa Port (Gulf side)", "port calls per day"],
  ["ports", "port362", "portcalls", "Fujairah (east coast)", "port calls per day"],
  ["ports", "port561", "portcalls", "Khor Fakkan (east coast)", "port calls per day"],
];
const RANGES = [["2025-01-01", "Since 2025"], ["2019-01-01", "Since 2019"]];

export async function initBigChart() {
  const root = $("#bigchart");
  if (!root) return;
  const [choke, ports, det, fresh, events] = await Promise.all([load("signal/chokepoints_daily.json"), load("signal/ports_daily.json"), load("signal/detection.json"), load("signal/freshness.json"), load("evidence/events.json")]);
  if (choke.meta.status !== "OK" || ports.meta.status !== "OK") { root.replaceChildren(el("p", { class: "no-data" }, "No data · PortWatch snapshot not available")); return; }
  const files = { chokepoints: choke, ports };
  let cur = 0, since = RANGES[0][0];
  const closure = events.data.events.find((e) => e.id === "hormuz-strikes-closure");

  const draw = () => {
    const [layer, id, field, name, unit] = SERIES[cur];
    const s = signalSeries(files[layer], id, field), rows = s.since(since), last = s.lastObserved();
    const base = baselineSamePeriod(s, last.date), fr = fresh.data.series.find((x) => x.portid === id);
    const lowCov = id === "port561";
    root.replaceChildren(
      el("div", { class: "bc-ctl" },
        el("label", {}, "Show ", el("select", { onchange: (e) => { cur = +e.target.value; draw(); } }, SERIES.map((x, i) => el("option", { value: i, selected: i === cur }, x[3])))),
        el("span", { class: "chart-controls", role: "group", "aria-label": "Time range" }, RANGES.map(([v, l]) => el("button", { class: "btn btn-secondary btn-sm", type: "button", "aria-pressed": String(v === since), onclick: () => { since = v; draw(); } }, l)))),
      el("div", { class: "bc-svg", id: "bc-svg" }),
      lowCov ? el("p", { class: "coverage-flag" }, "Low AIS coverage: these counts are far below the terminal's real traffic. Read direction only.") : "",
      el("div", { class: "bc-cards" },
        el("div", { class: "src-card" }, el("p", { class: "t-kicker" }, "Observed (IMF PortWatch)"), el("p", { class: "bc-n t-mono" }, fmt.one(last.ma7)), el("p", { class: "t-small" }, `${unit}, trailing 7-day mean ending ${fmt.date(last.date)}`),
          el("p", { class: "t-small t-muted" }, `Snapshot fetched ${fmt.date(choke.meta.snapshot_date)}; this series' last observation is ${fmt.date(fr?.latest_observation)}. No automatic refresh and no claim about current conditions.`), prov("REAL")),
        base ? el("div", { class: "src-card" }, el("p", { class: "t-kicker" }, "Same weeks, 2019 to 2022"), el("p", { class: "bc-n t-mono" }, fmt.one(base.mean)), el("p", { class: "t-small" }, `average of the 7-day mean around the same dates (${base.years} years)`),
          el("p", { class: "t-small t-muted" }, "A fixed old baseline: structural growth since 2022 can look like a lasting surge. There is no unsupported \"normal range\"."), prov("DERIVED")) : "",
        el("div", { class: "src-card src-card-warn" }, el("p", { class: "t-kicker" }, "What this count misses"), el("p", { class: "t-small" }, "PortWatch counts ships from AIS signals. Ships with AIS switched off are missed, and a missing day is not zero. Use the timing and direction of a change, not the exact volume. Port calls and strait transits are different units and are never added or compared as one."))));
    const host = $("#bc-svg"), W = Math.max(300, host.clientWidth || 760), H = W < 520 ? 280 : 360, m = { t: 16, r: W < 520 ? 12 : 150, b: 30, l: 44 };
    const svg = d3.select(host).append("svg").attr("viewBox", `0 0 ${W} ${H}`).attr("role", "img")
      .attr("aria-label", `${name}: ${unit}, seven-day mean since ${since}. Latest ${fmt.one(last.ma7)} on ${last.date}.`);
    const x = d3.scaleUtc().domain([new Date(`${since}T00:00:00Z`), rows.at(-1).t]).range([m.l, W - m.r]);
    const y = d3.scaleLinear().domain([0, d3.max([...rows.map((r) => r.ma7), base?.mean ?? 0]) * 1.08]).nice().range([H - m.b, m.t]);
    svg.append("g").attr("class", "grid-line").attr("transform", `translate(${m.l},0)`).call(d3.axisLeft(y).ticks(5).tickSize(-(W - m.l - m.r)).tickFormat(""));
    if (base) {
      svg.append("line").attr("x1", m.l).attr("x2", W - m.r).attr("y1", y(base.mean)).attr("y2", y(base.mean)).attr("stroke", C.muted).attr("stroke-dasharray", "6 4");
      if (W >= 520) svg.append("text").attr("x", W - m.r + 6).attr("y", y(base.mean) + 4).attr("class", "chart-label").text("2019–22 same weeks");
    }
    if (id === "chokepoint6" && closure && closure.date >= since) {
      const cx = x(new Date(`${closure.date}T00:00:00Z`));
      svg.append("line").attr("x1", cx).attr("x2", cx).attr("y1", m.t).attr("y2", H - m.b).attr("stroke", C.navy).attr("stroke-width", 1.5);
      svg.append("text").attr("x", W < 520 ? cx - 6 : cx + 6).attr("y", m.t + 12).attr("text-anchor", W < 520 ? "end" : "start").attr("class", "chart-label").text(`${fmt.date(closure.date)}: closure reported`);
    }
    svg.append("path").datum(rows).attr("fill", "none").attr("stroke", C.navy).attr("stroke-width", 2.5)
      .attr("d", d3.line().defined((r) => r.ma7 != null).x((r) => x(r.t)).y((r) => y(r.ma7)));
    svg.append("circle").attr("cx", x(last.t)).attr("cy", y(last.ma7)).attr("r", 5).attr("fill", C.highlight).attr("stroke", C.navy).attr("stroke-width", 1.5);
    if (W >= 520) svg.append("text").attr("x", x(last.t) - 10).attr("y", y(last.ma7) - 12).attr("text-anchor", "end").attr("class", "chart-label chart-label-burnt").text(`${fmt.date(last.date)}: ${fmt.one(last.ma7)} a day${base ? `, ${Math.round(100 * last.ma7 / base.mean)}% of the 2019–22 average` : ""}`);
    svg.append("g").attr("class", "axis").attr("transform", `translate(0,${H - m.b})`).call(d3.axisBottom(x).ticks(W < 520 ? 3 : 7).tickFormat(d3.utcFormat(since < "2022" ? "%Y" : "%b %y")).tickSizeOuter(0));
    svg.append("g").attr("class", "axis").attr("transform", `translate(${m.l},0)`).call(d3.axisLeft(y).ticks(5).tickSizeOuter(0));
    styleAxes(svg);
    svg.append("text").attr("class", "chart-label").attr("transform", `translate(12,${(m.t + H - m.b) / 2}) rotate(-90)`).attr("text-anchor", "middle").text(unit);
  };
  draw();
  document.addEventListener("atc:resize", draw);
  timeline(det.data, det.meta.snapshot_date);
}

// True-scale timeline: each holdout has its own labelled date axis (no shared evenly spaced axis).
function timeline(D, snapshot) {
  const root = $("#detect-timeline");
  if (!root) return;
  const rows = [
    ["Red Sea, 2023 to 2024 (formal holdout)", D.holdouts.find((h) => h.id === "red_sea_2023"), "chokepoint4", "Event date from a verified source"],
    ["Hormuz, 2026 (qualitative example, not a formal holdout)", D.holdouts.find((h) => h.id === "hormuz_2026"), "chokepoint6", "Event date from a secondary-confidence source"],
  ];
  root.replaceChildren(...rows.map(([title, h, pid, conf]) => {
    const s = h.series.find((x) => x.portid === pid), f = s.five_dates;
    const t0 = new Date(`${f.event}T00:00:00Z`), t1 = new Date(`${f.observation}T00:00:00Z`);
    const span = (t1 - t0) / 86400000, W = Math.min(640, Math.max(320, root.clientWidth || 640)), H = 124, pad = 24;
    const x = (t) => pad + ((t - t0) / (t1 - t0)) * (W - 2 * pad - 20);
    const svg = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${title}: event ${f.event}, first alert ${f.observation}, ${span} calendar days later."><line x1="${pad}" x2="${W - pad - 20}" y1="62" y2="62" stroke="#123746" stroke-width="3"/>
      <circle cx="${x(t0)}" cy="62" r="7" fill="#fff" stroke="#123746" stroke-width="2"/><circle cx="${x(t1)}" cy="62" r="7" fill="#F97316" stroke="#123746" stroke-width="2"/>
      <text x="${x(t0)}" y="38" class="chart-label" text-anchor="start">Event ${fmt.date(f.event)}</text><text x="${x(t1)}" y="38" class="chart-label" text-anchor="end">First alert ${fmt.date(f.observation)}</text>
      <text x="${(x(t0) + x(t1)) / 2}" y="86" class="chart-label chart-label-burnt" text-anchor="middle">${span} calendar days</text>
      <text x="${x(t1)}" y="112" class="chart-label" text-anchor="end">Planner decision date: unknown</text></svg>`;
    return el("div", { class: "tl-row" }, el("h4", {}, title), el("div", { html: svg }),
      el("p", { class: "t-small t-muted" }, `${conf}. Retrospective: the data used were fetched in the ${fmt.date(snapshot)} snapshot, when each observation was actually published is not known, and no real-time alert or decision is demonstrated.`));
  }));
}
