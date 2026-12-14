// Two maps, both drawn from the project's verified geometry (site/data/geo/*): a regional network map and a focused UAE diversion map.
// Route lines are the searoute geometry (DERIVED, schematic); inland corridors are SCHEMATIC straight lines with sourced status.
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
  if (kind === "chokepoint") g.append("path").attr("class", "map-pt choke").attr("d", "M0,-7L7,0L0,7L-7,0Z").attr("transform", `translate(${x},${y})`);
  else if (kind === "importer") g.append("rect").attr("class", "map-pt importer").attr("x", x - 7).attr("y", y - 7).attr("width", 14).attr("height", 14).attr("transform", `rotate(45 ${x} ${y})`);
  else if (kind === "inland") g.append("rect").attr("class", "map-pt inland").attr("x", x - 5).attr("y", y - 5).attr("width", 10).attr("height", 10);
  else g.append("circle").attr("class", "map-pt port").attr("cx", x).attr("cy", y).attr("r", 5.5);
};
const label = (g, x, y, text, o = {}) => g.append("text").attr("class", `map-lbl${o.cls ? " " + o.cls : ""}`).attr("x", x).attr("y", y).attr("text-anchor", o.anchor || "start").text(text);

function panel({ id, title, take, controls, legend }) {
  return el("figure", { class: "map-panel", id },
    el("figcaption", {}, el("span", { class: "fig-title" }, title), el("span", { class: "fig-take" }, take)),
    controls, el("div", { class: "map-stage" }), el("p", { class: "map-info", "aria-live": "polite" }), legend);
}
const swatch = (kind, color) => el("span", { class: `sw sw-${kind}`, style: `--c:${color}`, "aria-hidden": "true" });
const legendList = (items) => el("ul", { class: "map-legend", "aria-label": "Map key" }, items.map(([sw, text]) => el("li", {}, sw, text)));

export function drawMaps(geo, places, routes) {
  const host = $("#map");
  host.replaceChildren();
  rewind(geo.region); rewind(geo.uae_detail_land);
  const feat = Object.fromEntries(routes.sea_routes.features.map((f) => [f.properties.id, f]));
  const cor = Object.fromEntries(routes.inland_corridors.features.map((f) => [f.properties.id, f]));
  const pl = Object.fromEntries(places.map((p) => [p.id, p]));

  // ============================================================ 1. regional network
  const W = 960, H = 600;
  const proj = d3.geoMercator().fitExtent([[0, 0], [W, H]], { type: "MultiPoint", coordinates: [[30, 1], [80, 1], [80, 33], [30, 33]] });
  proj.clipExtent([[0, 0], [W, H]]);
  const path = d3.geoPath(proj);
  const on = { sha_jea: true, sha_kfk: true, rtm_jea_suez: false };
  const ctl = el("div", { class: "map-ctl", role: "group", "aria-label": "Choose which routes to show" },
    Object.entries(ROUTE).map(([id, r]) => el("button", { class: "map-chip", type: "button", "data-route": id, "aria-pressed": String(on[id]), style: `--c:${r.color}`, onclick: (e) => { on[id] = !on[id]; e.currentTarget.setAttribute("aria-pressed", String(on[id])); render1(); } }, swatch("line", r.color), r.name)));
  const p1 = panel({
    id: "map-region", title: "How ships reach the UAE", take: "Ships from Asia normally run through the Strait of Hormuz to reach Jebel Ali and Khalifa. Khor Fakkan and Fujairah lie outside the strait, on the Gulf of Oman.", controls: ctl,
    legend: legendList([[swatch("line", C.petrol), "Original route, through Hormuz"], [swatch("line", C.orange), "Diversion route, to the east coast"], [swatch("diamond", C.petrol), "Strait (chokepoint)"], [swatch("dot", "#fff"), "Port"], [swatch("arrow", C.petrol), "Direction of travel"]]),
  });
  const stage1 = p1.querySelector(".map-stage");
  const svg1 = d3.select(stage1).append("svg").attr("viewBox", `0 0 ${W} ${H}`).attr("role", "img")
    .attr("aria-label", "Regional map. The original route from Asia runs through the Strait of Hormuz to Jebel Ali. The diversion route stops at Khor Fakkan, outside the strait. Europe routes arrive via Suez.");
  svg1.append("rect").attr("width", W).attr("height", H).attr("fill", C.sea);
  svg1.append("g").selectAll("path").data(geo.region.features).join("path").attr("d", path).attr("fill", C.land).attr("stroke", C.landEdge).attr("stroke-width", 0.8);
  svg1.append("g").selectAll("path").data(geo.region.features.filter((f) => f.properties.name === "United Arab Emirates")).join("path").attr("d", path).attr("fill", C.uae).attr("stroke", C.uaeEdge).attr("stroke-width", 1);
  for (const [t, lon, lat, cls] of [["Arabian Sea", 65, 13.5, "water"], ["Persian Gulf", 51.6, 27.4, "water"], ["Gulf of Oman", 60.6, 23.4, "water"], ["Red Sea", 38.2, 19.5, "water"], ["Saudi Arabia", 44.5, 24.5, "land"], ["Iran", 54.5, 31.3, "land"], ["Oman", 56.5, 20.3, "land"], ["Yemen", 46.5, 15.6, "land"], ["India", 77.2, 22, "land"], ["Pakistan", 69.5, 29, "land"], ["Egypt", 31.8, 27, "land"]]) {
    const [x, y] = proj([lon, lat]); label(svg1, x, y, t, { anchor: "middle", cls: cls });
  }
  const gR = svg1.append("g"), gA = svg1.append("g"), gP = svg1.append("g");
  function render1() {
    gR.selectAll("*").remove(); gA.selectAll("*").remove();
    for (const id of ["rtm_jea_suez", "sha_jea", "sha_kfk"]) {
      if (!on[id]) continue;
      const r = ROUTE[id];
      const casing = gR.append("path").attr("d", path(feat[id])).attr("fill", "none").attr("stroke", "#fff").attr("stroke-width", id === "rtm_jea_suez" ? 5 : id === "sha_jea" ? 10 : 0).attr("stroke-linecap", "round").attr("opacity", 0.9);
      const line = gR.append("path").attr("class", "map-route2").attr("d", path(feat[id])).attr("stroke", r.color).attr("stroke-width", id === "rtm_jea_suez" ? 2.2 : id === "sha_jea" ? 7 : 3)
        .attr("stroke-dasharray", id === "rtm_jea_suez" ? "2 6" : null);
      line.append("title").text(`${feat[id].properties.label} · ${fmt.int(feat[id].properties.distance_nm)} nm (DERIVED, schematic)`);
      if (!reduced() && id !== "rtm_jea_suez") gA.append("path").attr("class", "map-flow").attr("d", path(feat[id])).attr("stroke", "#fff");
      arrows(gA, line.node(), id === "sha_kfk" ? "#fff" : r.color, id === "sha_jea" ? [0.3, 0.62, 0.92] : id === "sha_kfk" ? [0.45] : [0.3], id === "sha_kfk" ? 5 : 7);
      void casing;
    }
    const lines = Object.keys(on).filter((k) => on[k]).map((id) => { const p = feat[id].properties; return `${ROUTE[id].short}: ${fmt.int(p.distance_nm)} nautical miles, about ${p.days_at_assumed_speed} days at an assumed ${p.assumed_speed_kn} knots`; });
    p1.querySelector(".map-info").textContent = lines.length ? `${lines.join(" · ")}. Derived, schematic geometry; not for navigation.` : "Choose a route above to see its length.";
  }
  render1();
  for (const id of ["hormuz", "suez", "bab_el_mandeb"]) { const p = pl[id]; const [x, y] = proj([p.lon, p.lat]); if (x < 0 || x > W || y < 0 || y > H) continue; marker(gP, "chokepoint", x, y); label(gP, x + (id === "hormuz" ? 10 : 10), y + (id === "hormuz" ? -9 : 4), p.name, { cls: "strong" }); }
  for (const id of ["khor_fakkan", "salalah", "jeddah"]) { const p = pl[id]; const [x, y] = proj([p.lon, p.lat]); marker(gP, "port", x, y); label(gP, x + (id === "jeddah" ? -9 : 9), y + (id === "khor_fakkan" ? 18 : 4), p.name, { anchor: id === "jeddah" ? "end" : "start" }); }
  { const [x, y] = proj([pl.jebel_ali.lon, pl.jebel_ali.lat]); marker(gP, "port", x, y); label(gP, x - 9, y + 4, "Jebel Ali", { anchor: "end" }); label(svg1, x - 40, y + 30, "UAE", { anchor: "middle", cls: "uae" }); }
  label(svg1, W - 12, proj([76, 7])[1], "To Shanghai and Asia →", { anchor: "end", cls: "route-note" });
  label(svg1, 12, proj([30, 31.4])[1], "← To Europe via Suez", { cls: "route-note" });
  host.append(p1);

  // ============================================================ 2. UAE diversion
  const W2 = 960, H2 = 600, B = { lon: [51.4, 57.0], lat: [22.9, 27.3] };
  const proj2 = d3.geoMercator().fitExtent([[0, 0], [W2, H2]], { type: "MultiPoint", coordinates: [[B.lon[0], B.lat[0]], [B.lon[1], B.lat[0]], [B.lon[1], B.lat[1]], [B.lon[0], B.lat[1]]] });
  proj2.clipExtent([[0, 0], [W2, H2]]);
  const path2 = d3.geoPath(proj2);
  let mode = "both";
  const modes = [["both", "Compare both"], ["original", "Original route"], ["divert", "East-coast diversion"]];
  const ctl2 = el("div", { class: "map-ctl", role: "group", "aria-label": "Choose the route to highlight" },
    modes.map(([m, t]) => el("button", { class: "map-chip", type: "button", "aria-pressed": String(m === mode), "data-view": m, onclick: () => { mode = m; ctl2.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.view === mode))); render2(); } }, t)));
  const p2 = panel({
    id: "map-uae", title: "Original route versus east-coast diversion", take: "If the strait is blocked, a carrier may unload at Khor Fakkan instead. The boxes then reach the importer by truck, and only three truck slots are available.", controls: ctl2,
    legend: legendList([[swatch("line", C.petrol), "Original sea route"], [swatch("line", C.orange), "Diverted sea route"], [swatch("dash", C.orange), "Bonded truck corridor (schematic line)"], [swatch("dashgrey", C.grey), "Other corridors, in operation"], [swatch("dotgrey", C.grey), "Rail link under construction"], [swatch("diamond", C.petrol), "Strait"], [swatch("dot", "#fff"), "Port"], [swatch("square", C.orange), "Importer (fictional)"], [swatch("box", "#fff"), "Inland site"]]),
  });
  const svg2 = d3.select(p2.querySelector(".map-stage")).append("svg").attr("viewBox", `0 0 ${W2} ${H2}`).attr("role", "img")
    .attr("aria-label", "UAE map. The original route passes through the Strait of Hormuz and down the Gulf to Jebel Ali. The diversion route unloads at Khor Fakkan on the Gulf of Oman and continues by a schematic truck corridor to Khalifa Port, next to the importer's zone.");
  svg2.append("rect").attr("width", W2).attr("height", H2).attr("fill", C.sea);
  svg2.append("g").selectAll("path").data(geo.region.features).join("path").attr("d", path2).attr("fill", C.land).attr("stroke", C.landEdge).attr("stroke-width", 0.8);
  svg2.append("g").selectAll("path").data(geo.region.features.filter((f) => f.properties.name === "United Arab Emirates")).join("path").attr("d", path2).attr("fill", C.uae).attr("stroke", C.uaeEdge).attr("stroke-width", 1);
  svg2.append("g").selectAll("path").data(geo.uae_detail_borders.features).join("path").attr("d", path2).attr("fill", "none").attr("stroke", "#8AA6B3").attr("stroke-width", 1).attr("stroke-dasharray", "3 3");
  for (const [t, lon, lat, cls] of [["Persian Gulf", 52.3, 25.9, "water"], ["Gulf of Oman", 57.6 - 0.45, 24.55, "water"], ["UAE", 54.2, 23.9, "uae"], ["Saudi Arabia", 52.6, 23.3, "land"], ["Oman", 56.2, 23.35, "land"], ["Iran", 53.4, 27.05, "land"]]) { const [x, y] = proj2([lon, lat]); label(svg2, x, y, t, { anchor: "middle", cls }); }
  const gC = svg2.append("g"), gS = svg2.append("g"), gAr = svg2.append("g"), gM = svg2.append("g"), gT = svg2.append("g");
  const showCor = ["kfk_khl_landbridge"];
  function render2() {
    gC.selectAll("*").remove(); gS.selectAll("*").remove(); gAr.selectAll("*").remove();
    const dim = (m) => mode !== "both" && mode !== m;
    for (const f of routes.inland_corridors.features) {
      const id = f.properties.id; if (showCor.includes(id)) continue;
      gC.append("path").attr("d", path2(f)).attr("fill", "none").attr("stroke", C.grey).attr("stroke-width", 1.8).attr("stroke-dasharray", f.properties.status === "operational" ? "6 5" : "1.5 5").attr("stroke-linecap", "round").attr("opacity", mode === "both" ? 0.8 : 0.35)
        .append("title").text(`${f.properties.label} · ${f.properties.status.replace("_", " ")} as of ${f.properties.as_of} (schematic line)`);
    }
    const draw = (id, colour, m, w) => {
      gS.append("path").attr("d", path2(feat[id])).attr("fill", "none").attr("stroke", "#fff").attr("stroke-width", w + 4).attr("stroke-linecap", "round").attr("opacity", dim(m) ? 0.3 : 1);
      const ln = gS.append("path").attr("d", path2(feat[id])).attr("fill", "none").attr("stroke", colour).attr("stroke-width", w).attr("stroke-linecap", "round").attr("opacity", dim(m) ? 0.22 : 1);
      ln.append("title").text(`${feat[id].properties.label} · ${fmt.int(feat[id].properties.distance_nm)} nm (DERIVED, schematic)`);
      if (!dim(m)) { if (!reduced()) gS.append("path").attr("class", "map-flow").attr("d", path2(feat[id])).attr("stroke", "#fff"); arrows(gAr, ln.node(), colour, id === "sha_jea" ? [0.45, 0.8, 0.96] : [0.5, 0.9]); }
    };
    draw("sha_jea", C.petrol, "original", 4); draw("sha_kfk", C.orange, "divert", 4);
    const k = cor.kfk_khl_landbridge, kd = dim("divert");
    gS.append("path").attr("d", path2(k)).attr("fill", "none").attr("stroke", "#fff").attr("stroke-width", 8).attr("stroke-linecap", "round").attr("opacity", kd ? 0.3 : 1);
    const kl = gS.append("path").attr("d", path2(k)).attr("fill", "none").attr("stroke", C.orange).attr("stroke-width", 4).attr("stroke-dasharray", "9 6").attr("stroke-linecap", "round").attr("opacity", kd ? 0.22 : 1);
    kl.append("title").text(`${k.properties.label} · ${k.properties.status} as of ${k.properties.as_of} (schematic line)`);
    if (!kd) arrows(gAr, kl.node(), C.orange, [0.55]);
    const txt = { both: "Both routes start in Asia and share the ocean crossing. The original route needs the Strait of Hormuz. The diversion unloads at Khor Fakkan, then trucks the boxes inland.", original: `Original: Shanghai to Jebel Ali through Hormuz, ${fmt.int(feat.sha_jea.properties.distance_nm)} nautical miles (about ${feat.sha_jea.properties.days_at_assumed_speed} days at an assumed 16 knots).`, divert: `Diversion: Shanghai to Khor Fakkan, ${fmt.int(feat.sha_kfk.properties.distance_nm)} nautical miles (about ${feat.sha_kfk.properties.days_at_assumed_speed} days at an assumed 16 knots), then a bonded truck corridor. Road distances are not sourced, so none are shown.` }[mode];
    p2.querySelector(".map-info").textContent = `${txt} Derived, schematic geometry; not for navigation.`;
  }
  render2();
  const pts = [["hormuz", "chokepoint", -12, -2, "end"], ["khor_fakkan", "port", 12, -4, "start"], ["fujairah", "port", 12, 16, "start"], ["jebel_ali", "port", 12, -9, "start"], ["khalifa_port", "port", -10, 19, "end"], ["kezad", "importer", matchMedia("(max-width: 640px)").matches ? -14 : 12, matchMedia("(max-width: 640px)").matches ? 40 : 22, matchMedia("(max-width: 640px)").matches ? "end" : "start"], ["sohar", "port", 12, 4, "start"], ["icad", "inland", -10, 18, "end"]];
  for (const [id, kind, dx, dy, an] of pts) {
    const p = pl[id], [x, y] = proj2([p.lon, p.lat]);
    marker(gM, kind, x, y);
    label(gT, x + dx, y + dy, id === "kezad" ? "Importer at KEZAD (fictional)" : id === "icad" ? "ICAD" : p.name, { anchor: an, cls: kind === "importer" ? "importer" : kind === "chokepoint" ? "strong" : id === "khor_fakkan" || id === "jebel_ali" ? "key" : "" });
  }
  { const [x, y] = proj2([pl.hormuz.lon, pl.hormuz.lat]); label(gT, x - 12, y + 16, "Reported closure from 28 Feb 2026", { anchor: "end", cls: "alert" }); }
  host.append(p2);

  // Small screens get the routes as text, beside the simplified maps.
  const list = (items) => el("ul", { class: "map-list" }, items.map((t) => el("li", {}, t)));
  p1.querySelector(".map-info").after(list([
    "Original route: Asia, through the Strait of Hormuz, to Jebel Ali and Khalifa Port on the Gulf coast.",
    "Diversion: Asia to Khor Fakkan on the east coast, outside the strait.",
    "Context: Europe reaches the Gulf through the Suez Canal and also passes Hormuz."]));
  p2.querySelector(".map-info").after(list([
    "Through Hormuz: ship to Jebel Ali on the Gulf coast.",
    "Two ways in, second: ship to Khor Fakkan, then truck inland to the fictional importer at KEZAD (schematic)."]));
}
