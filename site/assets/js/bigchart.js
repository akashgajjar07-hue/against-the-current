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
const shortDate = (d) => new Date(`${d}T00:00:00Z`).toLocaleDateString("en-GB", { day: "numeric", month: "short", timeZone: "UTC" });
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
      base ? el("div", { class: "bc-callout", "data-pct": Math.round(100 * (last.ma7 / base.mean - 1)) },
        el("p", { class: "bc-call-n t-mono" }, `${last.ma7 < base.mean ? "−" : "+"}${Math.abs(Math.round(100 * (last.ma7 / base.mean - 1)))}%`),
        el("p", { class: "bc-call-t" }, `vs the 2019–22 average for the same weeks (${fmt.one(last.ma7)} a day on ${shortDate(last.date)} vs ${fmt.one(base.mean)}). ${name}, seven-day mean.`),
        el("p", { class: "t-small t-muted" }, "AIS-based: ships with AIS switched off are missed. Read timing and direction, not exact volume.")) : "",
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
      if (W >= 520) svg.append("text").attr("x", W - m.r + 6).attr("y", y(base.mean) - 9).attr("class", "chart-label").text("2019–22 same weeks");
    }
    if (closure && closure.date >= since) {
      const cx = x(new Date(`${closure.date}T00:00:00Z`));
      svg.append("rect").attr("class", "bc-after").attr("x", cx).attr("y", m.t).attr("width", Math.max(0, W - m.r - cx)).attr("height", H - m.b - m.t).attr("fill", "#F97316").attr("opacity", 0.09);
      svg.append("line").attr("x1", cx).attr("x2", cx).attr("y1", m.t).attr("y2", H - m.b).attr("stroke", C.navy).attr("stroke-width", 1.5);
      svg.append("text").attr("x", cx + 6).attr("y", m.t + 12).attr("class", "chart-label").text(W < 520 ? `Closed ${shortDate(closure.date)}` : `${fmt.date(closure.date)}: closure reported`);
    }
    svg.append("path").datum(rows).attr("fill", "none").attr("stroke", C.navy).attr("stroke-width", 2.5)
      .attr("d", d3.line().defined((r) => r.ma7 != null).x((r) => x(r.t)).y((r) => y(r.ma7)));
    svg.append("circle").attr("cx", x(last.t)).attr("cy", y(last.ma7)).attr("r", 5).attr("fill", C.highlight).attr("stroke", C.navy).attr("stroke-width", 1.5);
    svg.append("g").attr("class", "axis").attr("transform", `translate(0,${H - m.b})`).call(d3.axisBottom(x).ticks(W < 520 ? 3 : 7).tickFormat(d3.utcFormat(since < "2022" ? "%Y" : "%b %y")).tickSizeOuter(0));
    svg.append("g").attr("class", "axis").attr("transform", `translate(${m.l},0)`).call(d3.axisLeft(y).ticks(5).tickSizeOuter(0));
    styleAxes(svg);
    svg.append("text").attr("class", "chart-label").attr("transform", `translate(12,${(m.t + H - m.b) / 2}) rotate(-90)`).attr("text-anchor", "middle").text(unit);
  };
  draw();
  document.addEventListener("atc:resize", draw);
  timeline(det.data, det.meta.snapshot_date);
}

// Detection lags compared on one shared day scale (retrospective; no planner decision date is known).
function timeline(D, snapshot) {
  const root = $("#detect-timeline");
  if (!root) return;
  const rows = [
    ["Hormuz example", "A qualitative example, not a formal holdout. Event date from a secondary-confidence source.", D.holdouts.find((h) => h.id === "hormuz_2026"), "chokepoint6"],
    ["Red Sea holdout", "The formal holdout. Event date from a verified source.", D.holdouts.find((h) => h.id === "red_sea_2023"), "chokepoint4"],
  ].map(([name, note, h, pid]) => {
    const f = h.series.find((x) => x.portid === pid).five_dates;
    return { name, note, f, days: (new Date(`${f.observation}T00:00:00Z`) - new Date(`${f.event}T00:00:00Z`)) / 86400000 };
  });
  const max = Math.max(...rows.map((r) => r.days));
  root.replaceChildren(
    el("h4", {}, "Days from the event to the first alert"),
    el("ul", { class: "lag-list" }, rows.map((r) => el("li", { "data-days": r.days },
      el("p", { class: "lag-head" }, `${r.name}: `, el("strong", {}, `${r.days} days`)),
      el("span", { class: "lag-track", "aria-hidden": "true" }, el("i", { style: `width:${(r.days / max) * 100}%` })),
      el("p", { class: "t-small t-muted" }, `Event ${fmt.date(r.f.event)}, first alert ${fmt.date(r.f.observation)}. ${r.note}`)))),
    el("p", { class: "t-small" }, `Both bars share one scale, in calendar days. Planner decision date: unknown. Retrospective: the data used were fetched in the ${fmt.date(snapshot)} snapshot, when each observation was actually published is not known, and no real-time alert or decision is demonstrated.`));
}
