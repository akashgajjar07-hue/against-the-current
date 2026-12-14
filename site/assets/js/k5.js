// Chapter 02 additions: the K5 journey strip, the shelf countdown, and arrival-week distributions.
// K5 is an ASSUMED manifest row (not a real ship). Values come from teaching/illustrative_k5.json and model/cases.json.
import { C } from "./charts.js";
import { load, $, el, fmt } from "./util.js";
import { warehouse, SKUS, capsFrom, scaleNote } from "./warehouse.js";
import { box, palette } from "./art.js";
const ALT = ["Ship N1 waits outside the strait with two containers on board, K1 and K5.", "A crane and a request: the carrier is asked to unload K5 on the east coast.", "Three truck bays stand ready at the port; only two are free for your choice.", "The orange box reaches the warehouse and goes onto the racks.", "Stock on the shelf means customer orders can be filled."];

const SKU = { A_drill: "Drill kits", B_adhes: "Tile adhesive", C_LED: "LED panels" };

export async function initK5() {
  const host = $("#k5-journey");
  if (!host) return;
  const [tdoc, cdoc] = await Promise.all([load("teaching/illustrative_k5.json"), load("model/cases.json")]);
  const D = tdoc.data, CB = cdoc.data.cases.B;
  const wait = D.baseline_no_discretionary_diversion;
  const k5 = D.singles.find((s) => s.ids[0] === "K5");
  const dem = Object.fromEntries(CB.skus.map((s) => [s.id, s.weekly_demand]));
  const onHand = Object.fromEntries(CB.skus.map((s) => [s.id, s.on_hand]));
  const K5 = CB.containers.find((c) => c.id === "K5");
  let accepted = true, stage = 0, week = 3;

  // ---------- journey ----------
  const STAGES = [
    ["wait", "Waiting outside the strait", () => `Box K5 is on ship ${K5.vessel}: ${fmt.int(K5.contents.A_drill)} drill kits and ${fmt.int(K5.contents.C_LED)} LED panels. The strait is closed to most traffic, so the ship waits.`],
    ["request", "Ask for a diversion", () => accepted
      ? "The importer asks the carrier to unload K5 at Khor Fakkan on the east coast instead. In this path the carrier says yes."
      : "The importer asks the carrier to unload K5 at Khor Fakkan. In this path the carrier says no, so K5 stays on its contracted route."],
    ["slots", "Port and truck slots", () => accepted
      ? `K5 takes one of the two free truck slots for the road trip from Khor Fakkan to the warehouse. Transport cost: AED ${fmt.int(CB.containers[0].option_costs.KF)} instead of AED ${fmt.int(CB.containers[0].option_costs.WAIT)} for waiting.`
      : `No truck slot is used. K5 keeps waiting and pays the waiting route cost, AED ${fmt.int(CB.containers[0].option_costs.WAIT)}.`],
    ["stock", "Stock reaches the warehouse", () => accepted
      ? `Planned arrival: week ${CB.plan_weeks.KF}. The plan date is not a promise; real arrival can slip (see the week bars below).`
      : `Planned arrival: week ${CB.plan_weeks.WAIT}, after the strait reopens. Real arrival can slip later still.`],
    ["orders", "Customer orders", () => accepted
      ? `Orders waiting for drill kits and LED panels fall from ${fmt.int(wait.backlog_unit_weeks.A_drill)} to ${fmt.int(k5.backlog_unit_weeks.A_drill)} unit-weeks each, a modelled result for this one box.`
      : `Nothing changes: ${fmt.int(wait.backlog_unit_weeks.A_drill)} unit-weeks of drill kits and LED panels wait, because K5 is late.`],
  ];
  const strip = el("ol", { class: "k5-strip" }, STAGES.map(([k, title], i) =>
    el("li", { class: "k5-stage", "data-i": i }, el("span", { class: "k5-art" }, el("img", { src: `assets/img/port-signal/journey-0${i + 1}.webp`, alt: ALT[i], loading: "lazy", decoding: "async", width: 300, height: 490 })), el("span", { class: "k5-n t-mono" }, `0${i + 1}`), el("span", { class: "k5-t" }, title))));
  const marker = el("span", { class: "k5-marker", "aria-hidden": "true", html: `<svg viewBox="-20 -22 40 36">${box(-10, -10, -2, 20, 20, 12, palette.or, { ribs: 3 })}</svg>` });
  const rail = el("div", { class: "k5-rail" }, strip, marker);
  const caption = el("div", { class: "k5-caption", "aria-live": "polite" });
  const controls = el("div", { class: "k5-controls", role: "group", "aria-label": "Follow box K5" },
    el("button", { class: "btn btn-secondary btn-sm", type: "button", onclick: () => go(stage - 1), id: "k5-prev" }, "Back"),
    el("button", { class: "btn btn-primary btn-sm", type: "button", onclick: () => go(stage + 1), id: "k5-next" }, "Next stage"),
    el("span", { class: "k5-toggle", role: "group", "aria-label": "Carrier answer" },
      el("button", { class: "btn btn-secondary btn-sm", type: "button", "aria-pressed": "true", "data-acc": "1", onclick: () => setAcc(true) }, "Carrier says yes"),
      el("button", { class: "btn btn-secondary btn-sm", type: "button", "aria-pressed": "false", "data-acc": "0", onclick: () => setAcc(false) }, "Carrier says no")));
  host.replaceChildren(rail, controls, caption);

  function setAcc(v) { accepted = v; $$btn(); go(stage); renderShelves(); }
  function $$btn() { host.querySelectorAll("[data-acc]").forEach((b) => b.setAttribute("aria-pressed", String((b.dataset.acc === "1") === accepted))); }
  function go(i) {
    stage = Math.max(0, Math.min(4, i));
    strip.querySelectorAll(".k5-stage").forEach((n, j) => { n.classList.toggle("is-current", j === stage); n.classList.toggle("is-done", j < stage); const no = !accepted && j >= 1 && j <= 3; n.classList.toggle("is-rejected", no);
      // A refused box is still waiting: show the waiting art, never the acceptance art.
      const img = n.querySelector("img"); img.src = `assets/img/port-signal/journey-0${no ? 1 : j + 1}.webp`; img.alt = ALT[no ? 0 : j]; });
    marker.style.setProperty("--k5-i", String(stage));
    $("#k5-prev").disabled = stage === 0; $("#k5-next").disabled = stage === 4;
    const [, title, text] = STAGES[stage];
    caption.replaceChildren(el("h4", {}, `Stage ${stage + 1}: ${title}`), el("p", {}, text()),
      el("p", { class: "t-small t-muted" }, "K5 is a row in the assumed manifest, not a tracked vessel, and this is not a replay of a real event."));
  }

  // ---------- shelf countdown ----------
  const sc = $("#shelf-countdown");
  const wk = el("input", { type: "range", min: 1, max: 8, step: 1, value: 3, id: "shelf-week", "aria-valuetext": "Week 3", oninput: (e) => { week = +e.target.value; renderShelves(); } });
  const weekBtns = el("div", { class: "shelf-weeks", role: "group", "aria-label": "Jump to week" }, [1, 2, 3, 4, 5, 6, 7, 8].map((w) =>
    el("button", { class: "btn btn-secondary btn-sm", type: "button", "aria-pressed": String(w === 3), "data-w": w, onclick: () => { week = w; wk.value = w; renderShelves(); } }, `Wk ${w}`)));
  const caps = capsFrom(D);
  const whWait = warehouse({ title: "K5 waits", tag: "Original plan", compact: true, caps });
  const whAlt = warehouse({ title: "K5 diverted", tag: "", compact: true, caps });
  const grid = el("div", { class: "shelf-grid eng-whs" }, whWait.el, whAlt.el);
  const footnote = el("p", { class: "wh-foot t-small t-muted" }, scaleNote(caps));
  sc.replaceChildren(
    el("div", { class: "shelf-head" }, el("label", { for: "shelf-week" }, "Week ", el("strong", { id: "shelf-wk-n" }, "3"), " of 8"), wk), weekBtns, grid, footnote,
    el("p", { class: "t-small t-muted" }, "Shelf stock at the end of the week. Orders that could not be filled are shown as orders waiting. Same demand and arrival dates in both warehouses; only K5's route differs. Planned weeks and average demand, no air freight, no refusals other than the one you chose."));

  function markWeek() {
    const r = $("#arrival-dist .arr-now");
    if (!r) return;
    const x = +r.dataset.x0 + (week - +r.dataset.lo) * +r.dataset.cw;
    r.setAttribute("x", x); r.setAttribute("visibility", week >= +r.dataset.lo ? "visible" : "hidden"); r.dataset.week = week;
  }

  function renderShelves() {
    $("#shelf-wk-n").textContent = String(week); wk.setAttribute("aria-valuetext", `Week ${week}`);
    weekBtns.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(+b.dataset.w === week)));
    const alt = accepted ? k5 : wait; // carrier says no: K5 stays on its ship, which equals waiting
    const at = (d) => Object.fromEntries(SKUS.map((k) => [k.id, d.end_of_week_net_stock[k.id][week - 1]]));
    const rc = (d) => Object.fromEntries(SKUS.map((k) => [k.id, d.receipts_by_week[k.id][week - 1]]));
    whWait.update({ net: at(wait), receipts: rc(wait) });
    whAlt.update({ net: at(alt), receipts: rc(alt) });
    whAlt.el.querySelector(".wh-title").textContent = accepted ? "K5 diverted" : "K5 diversion refused";
    markWeek();
  }

  // ---------- arrival-week distributions: one shared week axis, one common probability scale ----------
  const dist = $("#arrival-dist");
  if (dist) {
    const L = [["WAIT", "Keep waiting", "contracted route", CB.plan_weeks.WAIT, C.navy], ["KF", "Divert, then truck from Khor Fakkan", "east-coast port", CB.plan_weeks.KF, C.highlight], ["AIR", "Air freight", "separately bought stock", CB.plan_weeks.AIR, C.positive]];
    const weeks = [...new Set(L.flatMap(([k]) => CB.distributions[k].map((d) => d.week)))].sort((a, b) => a - b);
    const lo = Math.min(...weeks), hi = Math.max(...weeks), n = hi - lo + 1;
    const W = 920, LAB = 290, X0 = LAB + 10, CW = (W - X0 - 20) / n, RH = 128, TOP = 8, BASE = 84, SC = 64 / Math.max(...L.flatMap(([k]) => CB.distributions[k].map((d) => d.p)));
    let g = "";
    for (let i = 0; i < n; i++) if (i % 2 === 0) g += `<rect x="${X0 + i * CW}" y="${TOP}" width="${CW}" height="${RH * L.length}" fill="#EEF5F8"/>`;
    g += `<rect class="arr-now" data-lo="${lo}" data-x0="${X0}" data-cw="${CW}" y="${TOP}" width="${CW}" height="${RH * L.length}" fill="none" stroke="${C.navy}" stroke-width="2" stroke-dasharray="4 3"/>`;
    L.forEach(([k, name, sub, plan, col], r) => {
      const y0 = TOP + r * RH, rows = CB.distributions[k];
      const mode = rows.reduce((m, d) => (d.p > m.p ? d : m), rows[0]);
      const early = rows.filter((d) => d.week <= plan).reduce((t, d) => t + d.p, 0);
      const wmin = Math.min(...rows.map((d) => d.week)), wmax = Math.max(...rows.map((d) => d.week));
      g += `<line x1="${LAB}" x2="${W - 10}" y1="${y0 + BASE}" y2="${y0 + BASE}" stroke="#9FB9C6"/>`;
      g += `<text x="0" y="${y0 + 24}" font-size="16" font-weight="700" fill="#123746">${name}</text><text x="0" y="${y0 + 46}" font-size="13" fill="#4A6572">${sub}</text>`;
      g += `<text x="0" y="${y0 + 68}" font-size="13" fill="#253C48">Most likely: week ${mode.week} (${fmt.pct0(mode.p)})</text><text x="0" y="${y0 + 86}" font-size="13" fill="#253C48">Possible: weeks ${wmin} to ${wmax}${wmax >= 9 ? "+" : ""}</text>`;
      g += `<text x="0" y="${y0 + 104}" font-size="13" fill="#253C48">On time or early: ${fmt.pct0(early)}</text>`;
      for (const d of rows) {
        const x = X0 + (d.week - lo) * CW, h = d.p * SC, isPlan = d.week === plan;
        g += `<rect class="arr-bar" data-route="${k}" data-week="${d.week}" data-p="${d.p}" x="${x + CW * 0.18}" y="${y0 + BASE - h}" width="${CW * 0.64}" height="${h}" fill="${col}" opacity="${isPlan ? 1 : 0.42}"${isPlan ? ` stroke="${C.navy}" stroke-width="2"` : ""}><title>Week ${d.week}${d.week >= 9 ? " or later" : ""}: ${fmt.pct0(d.p)} assumed chance${isPlan ? " (planned week)" : ""}</title></rect>`;
        g += `<text x="${x + CW / 2}" y="${y0 + BASE - h - 5}" font-size="13" text-anchor="middle" fill="#123746" font-weight="${isPlan ? 700 : 400}">${fmt.pct0(d.p)}</text>`;
        if (isPlan) g += `<path d="M${x + CW / 2 - 6} ${y0 + BASE + 14}h12l-6 -8z" fill="#fff" stroke="${C.navy}" stroke-width="1.5"/><text x="${x + CW / 2}" y="${y0 + BASE + 27}" font-size="12" text-anchor="middle" fill="#123746">Planned</text>`;
      }
    });
    for (let i = 0; i < n; i++) g += `<text x="${X0 + i * CW + CW / 2}" y="${TOP + RH * L.length + 20}" font-size="13" text-anchor="middle" fill="#123746">${lo + i >= 9 ? "Week 9+" : `Week ${lo + i}`}</text>`;
    const H = TOP + RH * L.length + 30;
    dist.replaceChildren(el("figure", { class: "arr" },
      el("figcaption", {}, el("span", { class: "prov prov-assumed" }, "Assumed"), " Every bar is an assumed chance of arriving in that week, not an observation. The dashed column is the week chosen on the shelves above. Bars share one scale, so heights compare directly across the three options."),
      el("div", { class: "arr-svg", tabindex: "0", role: "region", "aria-label": "Arrival chances chart (scrolls sideways on small screens)", html: `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Assumed chance of each arrival week for each option. ${L.map(([k, name, , plan]) => `${name}: planned week ${plan}`).join("; ")}.">${g}</svg>` })));
  }

  setAcc(true); renderShelves(); markWeek();
}
