// 01 Port Signal: map, route table, small multiples (REAL), detection episodes (DERIVED), freshness.
import { C } from "./charts.js";
import { d3, load, $, $$, el, fmt, prov, status, table, noData, bind, toggleGroup } from "./util.js";
import { signalSeries } from "./signal.js";
import { drawMaps } from "./maps.js";

const CHOKES = ["chokepoint6", "chokepoint4", "chokepoint1", "chokepoint7"]; // Hormuz first (highlighted)
const PORTS = ["port744", "port2025", "port362", "port561"];
// port561 is PortWatch's only Khor Fakkan entry (LOCODE AE KLF) but its counts are far below the terminal's traffic.
const LOW_COVERAGE = { port561: "Low AIS coverage — not a measure of terminal throughput" };

export async function initCh01() {
  const [region, places, routes, choke, ports, det, fresh, events] = await Promise.all([
    load("geo/region.json"), load("geo/places.json"), load("geo/routes.json"),
    load("signal/chokepoints_daily.json"), load("signal/ports_daily.json"),
    load("signal/detection.json"), load("signal/freshness.json"), load("evidence/events.json"),
  ]);

  drawMaps(region.data, places.data.places, routes.data);
  routeTable(routes.data);
  freshnessBadge(fresh);

  const ok = choke.meta.status === "OK" && ports.meta.status === "OK";
  if (!ok) {
    for (const id of ["#choke-multiples", "#port-multiples"]) noDataFrame($(id));
    noData($("#detection-table").parentElement, "No data · detection needs a validated PortWatch snapshot");
    return;
  }
  bind("alert-rule", det.data.method.alert_rule.split(";")[0]);
  const evs = events.data.events;
  const zByPort = Object.fromEntries(det.data.series.map((s) => [s.portid, s]));

  let since = toggleGroup($("#fig-choke"), "range", (v) => { since = v; drawAll(); });
  const drawAll = () => {
    multiples($("#choke-multiples"), choke, CHOKES, "n_total", since, { shared: true, highlight: "chokepoint6", evs, zByPort, unit: "transits / day" });
    multiples($("#port-multiples"), ports, PORTS, "portcalls", since, { shared: false, highlight: null, evs, zByPort, unit: "port calls / day" });
  };
  drawAll();
  document.addEventListener("atc:resize", drawAll);
  $("#choke-source").replaceChildren(sourceLines(choke.meta, `Daily_Chokepoints_Data · snapshot ${choke.meta.snapshot_date} · line = trailing 7-day mean of REAL daily counts; top strip = retrospective detection episode (DERIVED); gaps = no observation`));
  $("#port-source").replaceChildren(sourceLines(ports.meta, `Daily_Ports_Data · snapshot ${ports.meta.snapshot_date} · line = trailing 7-day mean · each panel on its own scale`));
  $("#detection-transform").textContent = det.meta.transformation || "";

  detectionTable(det.data, [...CHOKES, ...PORTS]);
  hormuzNote(choke, evs);
}

function noDataFrame(container) {
  container.replaceChildren();
  const frame = d3.select(container).append("div").attr("class", "no-data-frame");
  frame.append("p").attr("class", "no-data").text("No data · PortWatch snapshot not fetched or failed validation");
  frame.append("svg").attr("viewBox", "0 0 400 120").attr("role", "img").attr("aria-label", "No data")
    .append("rect").attr("width", 400).attr("height", 120).attr("fill", "url(#atc-nodata)").attr("stroke", C.navy);
}

function freshnessBadge(fresh) {
  const box = $("#freshness");
  if (fresh.meta.status !== "OK" || !fresh.data) { box.replaceChildren(el("p", { class: "no-data" }, "No data")); return; }
  const s = fresh.data.series;
  const maxLag = Math.max(...s.map((x) => x.lag_days));
  const latest = (layer) => s.filter((x) => x.layer === layer).map((x) => x.latest_observation).sort().at(-1);
  bind("lag", s.length ? `${Math.min(...s.map((x) => x.lag_days))}–${maxLag}` : "—");
  box.replaceChildren(
    el("div", {}, prov("REAL", "IMF PortWatch")),
    el("p", {}, `Chokepoints to ${fmt.date(latest("chokepoints"))}`, el("br"), `Ports to ${fmt.date(latest("ports"))}`),
    el("p", { class: "source-line" }, `Fetched ${fresh.data.fetched_at_utc.replace("T", " ").replace("Z", " UTC")} · lag up to ${maxLag} days · ${fresh.data.update_cadence}`),
    el("p", { class: "source-line" }, fresh.meta.attribution || ""),
  );
}

function routeTable(routes) {
  const rows = routes.sea_routes.features.map((f) => f.properties);
  table($("#route-table"), [
    { label: "Route", render: (r) => r.label },
    { label: "nm", num: true, render: (r) => fmt.int(r.distance_nm) },
    { label: "Days", num: true, render: (r) => fmt.one(r.days_at_assumed_speed) },
    { label: "Hormuz?", render: (r) => (r.traversed_passages.includes("ormuz") ? "Yes" : "No") },
  ], rows, "Sea routes (DERIVED, schematic; days at an ASSUMED speed)");
}

// ------------------------------------------------------------------ small multiples
function multiples(container, file, ids, field, since, opt) {
  container.replaceChildren();
  const series = ids.map((id) => signalSeries(file, id, field));
  const data = series.map((s) => s.since(since));
  const yMaxShared = d3.max(data.flat(), (r) => r.ma7) || 1;
  series.forEach((s, i) => {
    const rows = data[i];
    const last = s.lastObserved();
    const z = opt.zByPort[s.portid];
    const lastZ = z ? [...z.z].reverse().find((v) => v != null) : null;
    const st = lastZ == null ? ["normal", "Normal"] : lastZ <= -3 ? ["disrupted", "Disrupted"] : lastZ >= 3 ? ["watch", "Surge"] : Math.abs(lastZ) >= 2 ? ["watch", "Watch"] : ["normal", "Normal"];
    const wrap = el("div", { class: "multiple" },
      el("h4", {}, el("span", {}, s.name), status(st[0], st[1])),
      LOW_COVERAGE[s.portid] ? el("p", { class: "coverage-flag" }, LOW_COVERAGE[s.portid]) : "",
      el("p", { class: "latest" }, `${fmt.one(last?.ma7)} ${opt.unit}`, el("span", { class: "latest-sub" }, `7-day mean to ${fmt.date(last?.date)} · status from latest robust z ${lastZ == null ? "—" : lastZ.toFixed(1)} (DERIVED)`)),
    );
    container.append(wrap);
    const w = Math.max(260, wrap.clientWidth || 320), h = 170, m = { t: 8, r: 8, b: 22, l: 34 };
    const svg = d3.select(wrap).append("svg").attr("viewBox", `0 0 ${w} ${h}`).attr("role", "img")
      .attr("aria-label", `${s.name}: seven-day mean ${opt.unit} since ${since}; latest ${fmt.one(last?.ma7)} on ${last?.date}.`);
    svg.append("rect").attr("class", "panel-bg").attr("x", m.l).attr("y", m.t).attr("width", w - m.l - m.r).attr("height", h - m.t - m.b);
    const x = d3.scaleUtc().domain([new Date(`${since}T00:00:00Z`), rows.at(-1).t]).range([m.l, w - m.r]);
    const yMax = opt.shared ? yMaxShared : d3.max(rows, (r) => r.ma7) || 1;
    const y = d3.scaleLinear().domain([0, yMax * 1.05]).nice().range([h - m.b, m.t]);
    svg.append("g").attr("class", "grid-line").attr("transform", `translate(${m.l},0)`).call(d3.axisLeft(y).ticks(4).tickSize(-(w - m.l - m.r)).tickFormat(""));
    // detection episodes (DERIVED, retrospective)
    if (z) {
      const eps = z.alerts.filter((a) => a.end >= since);
      svg.append("g").selectAll("rect").data(eps).join("rect")
        .attr("x", (a) => x(new Date(`${a.run_start > since ? a.run_start : since}T00:00:00Z`)))
        .attr("width", (a) => Math.max(1.5, x(new Date(`${a.end}T00:00:00Z`)) - x(new Date(`${a.run_start > since ? a.run_start : since}T00:00:00Z`))))
        .attr("y", m.t).attr("height", 6).attr("fill", "url(#atc-hatch)").attr("stroke", C.navy).attr("stroke-width", 0.5)
        .append("title").text((a) => `Retrospective detection (${a.direction}) ${a.detection} → ${a.end}, extreme z ${a.extreme_z}`);
    }
    // event rules (REAL, dated)
    const evs = opt.evs.filter((e) => (e.series || []).includes(s.portid) && e.date >= since);
    svg.append("g").selectAll("line").data(evs).join("line")
      .attr("x1", (e) => x(new Date(`${e.date}T00:00:00Z`))).attr("x2", (e) => x(new Date(`${e.date}T00:00:00Z`)))
      .attr("y1", m.t + 6).attr("y2", m.t + 14).attr("stroke", C.navy).attr("stroke-width", 1)
      .append("title").text((e) => `${e.date} · ${e.title}`);
    const line = d3.line().defined((r) => r.ma7 != null).x((r) => x(r.t)).y((r) => y(r.ma7));
    const hi = opt.highlight === s.portid;
    svg.append("path").datum(rows).attr("fill", "none").attr("stroke", hi ? C.highlight : C.navy).attr("stroke-width", hi ? 2 : 1.5).attr("d", line);
    svg.append("g").attr("class", "axis").attr("transform", `translate(0,${h - m.b})`).call(d3.axisBottom(x).ticks(since < "2022" ? 4 : 3).tickFormat(d3.utcFormat(since < "2022" ? "%Y" : "%b %y")).tickSizeOuter(0));
    svg.append("g").attr("class", "axis").attr("transform", `translate(${m.l},0)`).call(d3.axisLeft(y).ticks(4).tickSizeOuter(0));
    if (hi && last) {
      svg.append("circle").attr("cx", x(last.t)).attr("cy", y(last.ma7)).attr("r", 3.5).attr("fill", C.highlight).attr("stroke", C.navy);
    }
  });
}

function detectionTable(det, ids) {
  const rows = [];
  for (const s of det.series) {
    if (!ids.includes(s.portid)) continue;
    for (const a of s.alerts) if (a.detection >= "2023-01-01") rows.push({ name: s.name, ...a });
  }
  rows.sort((a, b) => (a.detection < b.detection ? 1 : -1));
  const recent = rows.filter((r) => r.five_dates.event || r.days_beyond >= 60);
  table($("#detection-table"), [
    { label: "Series", render: (r) => r.name },
    { label: "Direction", render: (r) => (r.direction === "drop" ? status("disrupted", "Drop") : status("watch", "Surge")) },
    { label: "Event", render: (r) => r.five_dates.event || "—" },
    { label: "Detected", render: (r) => r.detection },
    { label: "Lasted to", render: (r) => r.end },
    { label: "Days", num: true, render: (r) => fmt.int(r.days_beyond) },
    { label: "Extreme z", num: true, render: (r) => r.extreme_z.toFixed(1) },
  ], recent, "Retrospective detection episodes since 2023 matched to a dated event or lasting 60+ days (DERIVED)");
}

// Context note: PortWatch (AIS) vs UKMTO count. Both numbers read from data files.
function hormuzNote(choke, evs) {
  const last = signalSeries(choke, "chokepoint6", "n_total").lastObserved();
  const uk = evs.find((e) => e.id === "ukmto-transits-week-18-nov");
  const usni = evs.find((e) => e.id === "usni-transits-below-10pct");
  if (!last || !uk?.figure) return;
  const f = uk.figure;
  const box = $("#hormuz-note");
  box.replaceChildren(
    el("h4", { id: "h-hormuz-note" }, "Why the Hormuz line sits so close to zero"),
    el("p", {}, "PortWatch (AIS-derived) shows a seven-day mean of about ", el("strong", {}, `${fmt.one(last.ma7)} transits a day`), ` to ${fmt.date(last.date)} `, prov("DERIVED"),
      ". UKMTO reported ", el("strong", {}, `${fmt.int(f.value)} ${f.unit}`), ` in the ${f.period} to ${fmt.date(f.period_end_date)} `, prov("REAL"), "."),
    el("p", {}, "AIS-based counts miss ships that transmit no AIS. These \"dark\" transits have been widely reported in this conflict",
      usni ? [" (", el("a", { href: usni.source_url, rel: "noopener" }, usni.source_name), ")"] : "",
      ". PortWatch therefore shows the direction and timing of the disruption, not exact traffic volumes."),
    el("p", { class: "source-line" }, "UKMTO figure: ", el("a", { href: uk.source_url, rel: "noopener" }, uk.source_name), ` (published ${uk.published}).`),
    el("p", { class: "source-line" }, `PortWatch figure: ${choke.meta.attribution}. ${choke.meta.transformation}`),
  );
}

// Exact IMF attribution plus the material-transformation statement, both read from the signal file's meta.
function sourceLines(meta, detail) {
  const frag = document.createDocumentFragment();
  frag.append(el("span", { class: "attribution" }, meta.attribution || "Source: International Monetary Fund, PortWatch"), el("br"),
    el("span", {}, detail), el("br"), el("span", { class: "transformation" }, meta.transformation || ""));
  return frag;
}
