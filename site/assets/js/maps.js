// Two maps, both drawn from the project's verified geometry (site/data/geo/*): a regional network map and a focused UAE diversion map.
// Route lines are the searoute geometry (DERIVED, schematic). Truck legs are SCHEMATIC straight lines between places in places.json;
// the sourced Khor Fakkan corridor record ends at Khalifa Port, and it is drawn here to the importer's zone (KEZAD) beside it.
// Nothing is invented: labels for seas and countries are cartographic captions only and carry no data.
import { d3, $, el, fmt } from "./util.js";

const C = { sea: "#D2E6EE", land: "#F8FAF8", landEdge: "#B5CBD5", uae: "#D9EEE8", uaeEdge: "#5F9C98", petrol: "#123746", orange: "#F97316", teal: "#007C83", red: "#B84316", grey: "#8AA6B3" };
const ROUTE = {
  sha_jea: { color: C.petrol, name: "Original route: through the Strait of Hormuz", short: "Original" },
  sha_kfk: { color: C.orange, name: "Diversion: to Khor Fakkan, outside the strait", short: "Diversion" },
  rtm_jea_suez: { color: C.teal, name: "Europe to the Gulf via Suez (context)", short: "Europe via Suez" },
};

function rewind(fc) {
  for (const f of fc.features) {
    if (!f.geometry) continue;
    const polys = f.geometry.type === "Polygon" ? [f.geometry.coordinates] : f.geometry.type === "MultiPolygon" ? f.geometry.coordinates : [];
    for (const poly of polys) for (const ring of poly) if (d3.geoArea({ type: "Polygon", coordinates: [ring] }) > 2 * Math.PI) ring.reverse();
  }
}
const reduced = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const NOTE = "Schematic, not for navigation.";

/** Direction arrows along a path, at the given fractions of its length (points the way the cargo travels: coordinate order). */
function arrows(g, pathNode, color, fracs, size = 7) {
  const L = pathNode.getTotalLength();
  if (!L) return;
  for (const f of fracs) {
    const a = pathNode.getPointAtLength(L * f), b = pathNode.getPointAtLength(Math.min(L, L * f + 3));
    const ang = (Math.atan2(b.y - a.y, b.x - a.x) * 180) / Math.PI;
    g.append("path").attr("class", "map-arrow").attr("d", `M${-size},${-size * 0.7}L${size * 0.9},0L${-size},${size * 0.7}Z`).attr("fill", color).attr("stroke", "#fff").attr("stroke-width", 1.2)
      .attr("transform", `translate(${a.x},${a.y}) rotate(${ang})`);
  }
}
const marker = (g, kind, x, y) => {
  if (kind === "closed") {
    g.append("path").attr("class", "map-pt closed").attr("d", "M0,-9L9,0L0,9L-9,0Z").attr("transform", `translate(${x},${y})`);
    g.append("path").attr("d", "M-3,-3L3,3M3,-3L-3,3").attr("stroke", "#fff").attr("stroke-width", 2).attr("transform", `translate(${x},${y})`);
  } else if (kind === "importer") g.append("rect").attr("class", "map-pt importer").attr("x", x - 7).attr("y", y - 7).attr("width", 14).attr("height", 14);
  else if (kind === "inland") g.append("rect").attr("class", "map-pt inland").attr("x", x - 5).attr("y", y - 5).attr("width", 10).attr("height", 10);
  else g.append("circle").attr("class", "map-pt port").attr("cx", x).attr("cy", y).attr("r", 5.5);
};
const label = (g, x, y, text, o = {}) => g.append("text").attr("class", `map-lbl${o.cls ? " " + o.cls : ""}`).attr("x", x).attr("y", y).attr("text-anchor", o.anchor || "start").text(text);
const leader = (g, x1, y1, x2, y2) => g.append("line").attr("class", "map-leader").attr("x1", x1).attr("y1", y1).attr("x2", x2).attr("y2", y2);

function panel({ id, title, take, controls, after, legend }) {
  return el("figure", { class: "map-panel", id },
    el("figcaption", {}, el("span", { class: "fig-title" }, title), el("span", { class: "fig-take" }, take)),
    controls, el("div", { class: "map-stage" }), el("p", { class: "map-info", "aria-live": "polite" }), after || "", legend);
}
const swatch = (kind, color) => el("span", { class: `sw sw-${kind}`, style: `--c:${color}`, "aria-hidden": "true" });
const legendList = (items) => el("ul", { class: "map-legend", "aria-label": "Map key" }, items.map(([sw, text]) => el("li", {}, sw, text)));
const LEGEND = () => [[swatch("line", C.petrol), "Sea route"], [swatch("dash", C.petrol), "Truck route (schematic)"], [swatch("dot", "#fff"), "Port"], [swatch("square", C.orange), "Importer (fictional)"], [swatch("diamond", C.red), "Closed strait (reported)"]];

/** Route chooser shared by both maps: the route not chosen is dimmed, never removed. */
function chooser(onPick) {
  const modes = [["both", "Both routes"], ["original", "Original route"], ["divert", "East-coast diversion"]];
  const ctl = el("div", { class: "map-ctl", role: "group", "aria-label": "Choose the route to highlight" },
    modes.map(([m, t]) => el("button", { class: "map-chip", type: "button", "aria-pressed": String(m === "both"), "data-view": m,
      onclick: () => { ctl.querySelectorAll("button[data-view]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.view === m))); onPick(m); } }, t)));
  return ctl;
}

function base(host, W, H, proj, geo, label_) {
  const svg = d3.select(host).append("svg").attr("viewBox", `0 0 ${W} ${H}`).attr("role", "img").attr("aria-label", label_);
  const path = d3.geoPath(proj);
  svg.append("rect").attr("width", W).attr("height", H).attr("fill", C.sea);
  svg.append("g").selectAll("path").data(geo.region.features).join("path").attr("d", path).attr("fill", C.land).attr("stroke", C.landEdge).attr("stroke-width", 0.8);
  svg.append("g").selectAll("path").data(geo.region.features.filter((f) => f.properties.name === "United Arab Emirates")).join("path").attr("d", path).attr("fill", C.uae).attr("stroke", C.uaeEdge).attr("stroke-width", 1);
  return { svg, path };
}

/** A route drawn once and kept: choosing another route only changes opacity (CSS crossfades it) and rebuilds the flow layer. */
function route(g, gA, d, colour, width, { dash, stops = [0.5] } = {}) {
  const casing = g.append("path").attr("class", "map-casing").attr("d", d).attr("fill", "none").attr("stroke", "#fff").attr("stroke-width", width + 4).attr("stroke-linecap", "round");
  const ln = g.append("path").attr("class", "map-route2").attr("d", d).attr("fill", "none").attr("stroke", colour).attr("stroke-width", width).attr("stroke-dasharray", dash || null);
  const marks = gA.append("g").attr("class", "map-arrows");
  arrows(marks, ln.node(), colour, stops);
  ln.setDim = (dim) => { casing.attr("opacity", dim ? 0.3 : 1); ln.attr("opacity", dim ? 0.2 : 1); marks.attr("opacity", dim ? 0 : 1); };
  return ln;
}
/** Flowing dashes along a path, in coordinate order (the way the cargo travels). */
const flow = (g, d, cls, stroke) => (g.select("g.map-flow-layer").node() ? g.select("g.map-flow-layer") : g.append("g").attr("class", "map-flow-layer")).append("path").attr("class", `map-flow ${cls}`).attr("d", d).attr("stroke", stroke);
/** The sea route up to the closed strait: the same geometry, cut at the vertex nearest Hormuz. */
function upTo(feature, place) {
  const c = feature.geometry.coordinates;
  const i = c.reduce((best, q, k) => (d3.geoDistance(q, [place.lon, place.lat]) < d3.geoDistance(c[best], [place.lon, place.lat]) ? k : best), 0);
  return { type: "LineString", coordinates: c.slice(0, i + 1) };
}
/** One small box travelling sea leg then truck leg, about every 7 s (SMIL, paused with the flow). */
function traveller(g, sea, truck, colour) {
  if (!sea || !truck) return;
  const dot = g.append("circle").attr("class", "map-traveller").attr("r", 5.5).attr("fill", colour);
  dot.append("animateMotion").attr("dur", "7s").attr("repeatCount", "indefinite").attr("calcMode", "paced").attr("path", sea + truck.replace(/M/g, "L"));
}

/** Motion is on unless the visitor asks for reduced motion; then they can opt in. It only runs while the map is on screen. */
let observers = [], motionListener = null;
function motion(fig, ctl) {
  const svg = fig.querySelector(".map-stage svg"), query = window.matchMedia("(prefers-reduced-motion: reduce)");
  let asked = false, visible = false;
  const btn = el("button", { class: "map-chip map-play", type: "button", "aria-pressed": "false", onclick: () => { asked = !asked; apply(); } });
  ctl.append(btn);
  function apply() {
    const on = !query.matches || asked;
    btn.hidden = !query.matches;
    btn.textContent = asked ? "Pause animation" : "Play animation";
    btn.setAttribute("aria-pressed", String(asked));
    fig.classList.toggle("motion-on", on);
    fig.classList.toggle("in-view", visible);
    if (on && visible) svg.unpauseAnimations(); else svg.pauseAnimations();
  }
  const io = new IntersectionObserver((e) => { visible = e[e.length - 1].isIntersecting; apply(); });
  io.observe(fig.querySelector(".map-stage"));
  observers.push(io);
  query.addEventListener("change", apply);
  motionListener = [...(motionListener || []), () => query.removeEventListener("change", apply)];
  apply();
}

let lastArgs = null;
export function drawMaps(geo, places, routes) {
  if (!lastArgs) document.addEventListener("atc:resize", () => { const w = $("#map").clientWidth; if (w && w !== lastArgs.width) drawMaps(...lastArgs.args); });
  const host = $("#map");
  host.replaceChildren();
  observers.forEach((o) => o.disconnect()); (motionListener || []).forEach((off) => off()); observers = []; motionListener = null;
  lastArgs = { args: [geo, places, routes], width: host.clientWidth };
  rewind(geo.region); rewind(geo.uae_detail_land);
  const feat = Object.fromEntries(routes.sea_routes.features.map((f) => [f.properties.id, f]));
  const pl = Object.fromEntries(places.map((p) => [p.id, p]));
  const line = (...ids) => ({ type: "LineString", coordinates: ids.map((i) => [pl[i].lon, pl[i].lat]) });
  const nm = (id) => `${fmt.int(feat[id].properties.distance_nm)} nautical miles, about ${feat[id].properties.days_at_assumed_speed} days at an assumed ${feat[id].properties.assumed_speed_kn} knots`;

  // ============================================================ 1. regional network
  const notes = [
    ["1", "Ships arrive from Asia."],
    ["2", "Strait of Hormuz: closure reported from 28 Feb 2026 (secondary-source date)."],
    ["3a", "Original route: through the strait to the Gulf ports."],
    ["3b", "Diversion: unload at Khor Fakkan, then truck inland."]];
  const p1 = panel({
    id: "map-region", title: "How ships reach the UAE", take: "Normally through the Strait of Hormuz. The diversion stops outside it.",
    controls: chooser((m) => { mode1 = m; render1(); }),
    after: el("ol", { class: "map-notes" }, notes.map(([n, t]) => el("li", {}, el("span", { class: "map-num" }, n), t))),
    legend: legendList([[swatch("line", C.petrol), "Original sea route"], [swatch("line", C.orange), "Diversion sea route"], [swatch("diamond", C.red), "Closed strait (reported)"]]),
  });
  host.append(p1);
  const stage1 = p1.querySelector(".map-stage");
  const W = Math.max(300, Math.round(stage1.clientWidth || 960)), narrow = W < 900;
  const H = Math.round(W * (W < 640 ? 1.05 : narrow ? 0.8 : 0.58));
  // The view always lies inside the land data (30–80° E, 0–35° N), so no blank strips show at the edges.
  const [lon0, lon1, latMid] = narrow ? [46, 66, 22] : [30.4, 79.6, 19];
  const proj = d3.geoMercator().center([(lon0 + lon1) / 2, latMid]).scale(W / ((lon1 - lon0) * Math.PI / 180)).translate([W / 2, H / 2]);
  proj.clipExtent([[0, 0], [W, H]]);
  const { svg: svg1, path } = base(stage1, W, H, proj, geo, "Regional map. 1, ships arrive from Asia. 2, the Strait of Hormuz, reported closed from 28 February 2026. 3a, the original route through the strait to the Gulf ports. 3b, the diversion to Khor Fakkan, outside the strait, then by truck inland.");
  const captions = narrow ? [["Iran", 54.5, 29.6, "land"], ["Saudi Arabia", 48.8, 20.5, "land"], ["Oman", 56.3, 20.5, "land"], ["Arabian Sea", 62, 15.5, "water"]]
    : [["Arabian Sea", 65, 13.5, "water"], ["Red Sea", 38.2, 19.5, "water"], ["Saudi Arabia", 44.5, 24.5, "land"], ["Iran", 54.5, 31.3, "land"], ["Oman", 56.5, 20.3, "land"], ["Yemen", 46.5, 15.6, "land"], ["India", 76.5, 22, "land"], ["Pakistan", 69.5, 29, "land"], ["Egypt", 33, 27, "land"]];
  for (const [t, lon, lat, cls] of captions) { const [x, y] = proj([lon, lat]); label(svg1, x, y, t, { anchor: "middle", cls }); }
  const gR = svg1.append("g"), gF = svg1.append("g"), gA = svg1.append("g"), gV = svg1.append("g"), gM = svg1.append("g");
  let mode1 = "both";
  const sea = route(gR, gA, path(feat.sha_jea), C.petrol, 7, { stops: narrow ? [0.82] : [0.3, 0.7] });
  const alt = route(gR, gA, path(feat.sha_kfk), C.orange, 3, { stops: [0.8] });
  const altTruck = route(gR, gA, path(line("khor_fakkan", "kezad")), C.orange, 3, { dash: "9 6", stops: [] });
  function render1() {
    for (const g of [gF, gV]) g.selectAll("*").remove();
    const dim = (m) => mode1 !== "both" && mode1 !== m;
    sea.setDim(dim("original")); alt.setDim(dim("divert")); altTruck.setDim(dim("divert"));
    if (!dim("original")) flow(gF, path(feat.sha_jea), "map-flow-sea", "#fff");
    else flow(gF, path(upTo(feat.sha_jea, pl.hormuz)), "map-flow-sea map-flow-blocked", C.petrol);
    if (!dim("divert")) {
      flow(gF, path(feat.sha_kfk), "map-flow-sea map-flow-thin", "#fff");
      flow(gF, path(line("khor_fakkan", "kezad")), "map-flow-truck", "#FFD2AE");
      traveller(gV, path(feat.sha_kfk), path(line("khor_fakkan", "kezad")), C.orange);
    }
    if (mode1 === "original") traveller(gV, path(feat.sha_jea), path(line("jebel_ali", "kezad")), C.petrol);
    svg1.classed("is-blocked", mode1 === "divert");
    p1.querySelector(".map-info").textContent = `${{ both: "Ships from Asia reach the Gulf through Hormuz; the diversion stops short, on the east coast.",
      original: `Original: through the Strait of Hormuz to Jebel Ali, ${nm("sha_jea")}.`,
      divert: `Diversion: to Khor Fakkan, ${nm("sha_kfk")}, then truck inland.` }[mode1]} ${NOTE}`;
  }
  render1();
  { // highlight box around Hormuz
    const [x0, y0] = proj([55.6, 27.4]), [x1, y1] = proj([57.5, 25.9]);
    gM.append("rect").attr("class", "map-highlight").attr("x", x0).attr("y", y0).attr("width", x1 - x0).attr("height", y1 - y0);
    const [hx, hy] = proj([pl.hormuz.lon, pl.hormuz.lat]); gM.append("circle").attr("class", "map-pulse").attr("cx", hx).attr("cy", hy).attr("r", 12); marker(gM, "closed", hx, hy);
  }
  const badge = (n, lon, lat, dx, dy) => {
    const [x, y] = proj([lon, lat]), k = narrow ? 0.75 : 1;
    if (dx || dy) { leader(gM, x, y, x + dx * k, y + dy * k); gM.append("circle").attr("cx", x).attr("cy", y).attr("r", 3.5).attr("fill", C.petrol); }
    const g = gM.append("g").attr("class", "map-badge").attr("data-n", n).attr("transform", `translate(${x + dx * k},${y + dy * k})`);
    g.append("circle").attr("r", 14);
    g.append("text").attr("text-anchor", "middle").attr("y", 4.5).text(n);
  };
  badge("1", 62.4, 21.45, 0, 0);
  badge("2", pl.hormuz.lon, pl.hormuz.lat, 62, -48);
  badge("3a", 55.25, 25.65, -84, 50);
  badge("3b", pl.khor_fakkan.lon, pl.khor_fakkan.lat, 66, 40);
  if (!narrow) {
    for (const [id, dx, dy, an] of [["suez", 10, 4, "start"], ["salalah", 9, 4, "start"]]) { const [x, y] = proj([pl[id].lon, pl[id].lat]); marker(gM, "port", x, y); label(gM, x + dx, y + dy, pl[id].name, { anchor: an }); }
    label(svg1, W - 12, H - 12, "To Shanghai and Asia →", { anchor: "end", cls: "route-note" });
  }

  // ============================================================ 2. UAE diversion
  let mode = "both", others = false;
  const ctl2 = chooser((m) => { mode = m; render2(); });
  const toggle = el("button", { class: "map-chip map-toggle", type: "button", "aria-pressed": "false", onclick: () => { others = !others; toggle.setAttribute("aria-pressed", String(others)); render2(); } }, "Show other corridors");
  ctl2.append(toggle);
  const extraKey = el("ul", { class: "map-legend map-legend-extra", "aria-label": "Key to other corridors", hidden: true },
    [[swatch("dashgrey", C.grey), "Other truck and rail corridors, in operation"], [swatch("dotgrey", C.grey), "Rail link under construction"], [swatch("box", "#fff"), "Inland site (ICAD)"]].map(([sw, t]) => el("li", {}, sw, t)));
  const p2 = panel({ id: "map-uae", title: "Original route versus east-coast diversion", take: "If the strait is blocked, a carrier may unload at Khor Fakkan. The boxes then go by truck, with only three truck slots.", controls: ctl2, legend: legendList(LEGEND()) });
  p2.append(extraKey);
  host.append(p2);
  const stage2 = p2.querySelector(".map-stage");
  const W2 = Math.max(300, Math.round(stage2.clientWidth || 960)), slim = W2 < 640;
  const H2 = Math.round(W2 * (slim ? 1.02 : 0.58));
  const [blon, blat] = slim ? [[53.7, 57.25], [23.7, 27.1]] : [[51.4, 57.6], [23.4, 27.1]];
  const proj2 = d3.geoMercator().fitExtent([[0, 0], [W2, H2]], { type: "MultiPoint", coordinates: [[blon[0], blat[0]], [blon[1], blat[0]], [blon[1], blat[1]], [blon[0], blat[1]]] });
  proj2.clipExtent([[0, 0], [W2, H2]]);
  const { svg: svg2, path: path2 } = base(stage2, W2, H2, proj2, geo, "UAE map. The original route passes through the Strait of Hormuz and down the Gulf to Jebel Ali, then a short truck leg to the importer at KEZAD. The diversion unloads at Khor Fakkan on the Gulf of Oman and goes by truck straight to the importer.");
  for (const [t, lon, lat, cls] of slim ? [["Persian Gulf", 54.5, 26.2, "water"], ["UAE", 55.3, 23.95, "uae"], ["Iran", 54.6, 26.95, "land"]] : [["Persian Gulf", 52.8, 26.1, "water"], ["Gulf of Oman", 57.05, 24.85, "water"], ["UAE", 53.6, 23.95, "uae"], ["Iran", 53.4, 26.95, "land"], ["Saudi Arabia", 52.2, 23.55, "land"]]) {
    const [x, y] = proj2([lon, lat]); label(svg2, x, y, t, { anchor: "middle", cls });
  }
  const gC = svg2.append("g"), gS = svg2.append("g"), gF2 = svg2.append("g"), gAr = svg2.append("g"), gV2 = svg2.append("g"), gM2 = svg2.append("g");
  // [place, marker, label dx, dy, anchor, text]; a leader line is drawn when the label sits away from its point.
  const PTS = [["hormuz", "closed", -16, -2, "end", "Strait of Hormuz"], ["khor_fakkan", "port", slim ? -8 : 14, -10, slim ? "end" : "start", "Khor Fakkan"], ["fujairah", "port", 14, 16, "start", "Fujairah"],
    ["jebel_ali", "port", slim ? 9 : 14, 2, "start", "Jebel Ali"], ["khalifa_port", "port", -12, -6, "end", slim ? "Khalifa" : "Khalifa Port"], ["kezad", "importer", slim ? 4 : -26, 46, slim ? "middle" : "end", slim ? "Importer (fictional)" : "Importer at KEZAD (fictional)"]];
  const EXTRA = [["icad", "inland", -22, 30, "end", "ICAD"], ["sohar", "port", 12, 14, "start", "Sohar"]];
  const orig = route(gS, gAr, path2(feat.sha_jea), C.petrol, 4, { stops: slim ? [0.9] : [0.86, 0.93] });
  const origTruck = route(gS, gAr, path2(line("jebel_ali", "kezad")), C.petrol, 3, { dash: "9 6", stops: [] }).attr("data-leg", "original-truck");
  const div = route(gS, gAr, path2(feat.sha_kfk), C.orange, 4, { stops: [0.985] });
  const divTruck = route(gS, gAr, path2(line("khor_fakkan", "kezad")), C.orange, 4, { dash: "9 6", stops: [0.55] }).attr("data-leg", "divert-truck");
  function render2() {
    for (const g of [gC, gF2, gV2, gM2]) g.selectAll("*").remove();
    const dim = (m) => mode !== "both" && mode !== m;
    extraKey.hidden = !others;
    if (others) for (const f of routes.inland_corridors.features) {
      if (f.properties.id === "kfk_khl_landbridge") continue;
      gC.append("path").attr("class", "map-other").attr("d", path2(f)).attr("fill", "none").attr("stroke", C.grey).attr("stroke-width", 1.8).attr("stroke-dasharray", f.properties.status === "operational" ? "6 5" : "1.5 5").attr("stroke-linecap", "round")
        .append("title").text(`${f.properties.label} · ${f.properties.status.replace("_", " ")} as of ${f.properties.as_of} (schematic line)`);
    }
    orig.setDim(dim("original")); origTruck.setDim(dim("original")); div.setDim(dim("divert")); divTruck.setDim(dim("divert"));
    if (!dim("original")) {
      flow(gF2, path2(feat.sha_jea), "map-flow-sea", "#fff");
      flow(gF2, path2(line("jebel_ali", "kezad")), "map-flow-truck", "#9CC3D5");
    } else flow(gF2, path2(upTo(feat.sha_jea, pl.hormuz)), "map-flow-sea map-flow-blocked", C.petrol);
    if (!dim("divert")) {
      flow(gF2, path2(feat.sha_kfk), "map-flow-sea", "#fff");
      flow(gF2, path2(line("khor_fakkan", "kezad")), "map-flow-truck", "#FFD2AE");
      traveller(gV2, path2(feat.sha_kfk), path2(line("khor_fakkan", "kezad")), C.orange);
    }
    if (mode === "original") traveller(gV2, path2(feat.sha_jea), path2(line("jebel_ali", "kezad")), C.petrol);
    svg2.classed("is-blocked", mode === "divert");
    if (mode === "divert") { const [x, y] = proj2([pl.hormuz.lon, pl.hormuz.lat]); gM2.append("circle").attr("class", "map-pulse").attr("cx", x).attr("cy", y).attr("r", 12); }
    for (const [id, kind, dx, dy, an, text] of [...PTS, ...(others ? EXTRA : [])]) {
      const p = pl[id], [x, y] = proj2([p.lon, p.lat]);
      if (Math.hypot(dx, dy) > 24) leader(gM2, x, y, x + (an === "end" ? dx + 4 : an === "start" ? dx - 4 : 0), y + (dy > 0 ? dy - 14 : dy + 3));
      marker(gM2, kind, x, y);
      label(gM2, x + dx, y + dy, text, { anchor: an, cls: kind === "importer" ? "importer" : kind === "closed" ? "strong" : "" }).attr("data-place", id);
      if (id === "hormuz") label(gM2, x + dx, y + dy + 17, slim ? "Closed 28 Feb 2026" : "Reported closed from 28 Feb 2026", { anchor: an, cls: "alert" });
    }
    p2.querySelector(".map-info").textContent = `${{ both: "Navy: through Hormuz to the Gulf coast. Orange: unload at Khor Fakkan, then truck to the importer.",
      original: `Original: Shanghai to Jebel Ali through Hormuz, ${nm("sha_jea")}, then a short truck leg to the importer.`,
      divert: `Diversion: Shanghai to Khor Fakkan, ${nm("sha_kfk")}, then truck inland. Road distances are not sourced, so none are shown.` }[mode]} ${NOTE}`;
  }
  render2();
  motion(p1, p1.querySelector(".map-ctl"));
  motion(p2, ctl2);
}
