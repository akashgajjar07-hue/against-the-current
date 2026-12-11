// Chapter 02 additions: the K5 journey strip, the shelf countdown, and arrival-week distributions.
// K5 is an ASSUMED manifest row (not a real ship). Values come from teaching/illustrative_k5.json and model/cases.json.
import { load, $, el, fmt } from "./util.js";
import { warehouse, SKUS } from "./warehouse.js";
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
    strip.querySelectorAll(".k5-stage").forEach((n, j) => { n.classList.toggle("is-current", j === stage); n.classList.toggle("is-done", j < stage); n.classList.toggle("is-rejected", !accepted && j >= 1 && j <= 3); });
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
  const whWait = warehouse({ title: "K5 waits", tag: "Original plan", compact: true });
  const whAlt = warehouse({ title: "K5 diverted", tag: "", compact: true });
  const grid = el("div", { class: "shelf-grid eng-whs" }, whWait.el, whAlt.el);
  sc.replaceChildren(
    el("div", { class: "shelf-head" }, el("label", { for: "shelf-week" }, "Week ", el("strong", { id: "shelf-wk-n" }, "3"), " of 8"), wk), weekBtns, grid,
    el("p", { class: "t-small t-muted" }, "Shelf stock at the end of the week. Orders that could not be filled are shown as orders waiting. Same demand and arrival dates in both warehouses; only K5's route differs. Planned weeks and average demand, no air freight, no refusals other than the one you chose."));

  function renderShelves() {
    $("#shelf-wk-n").textContent = String(week); wk.setAttribute("aria-valuetext", `Week ${week}`);
    weekBtns.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(+b.dataset.w === week)));
    const alt = accepted ? k5 : wait; // carrier says no: K5 stays on its ship, which equals waiting
    const at = (d) => Object.fromEntries(SKUS.map((k) => [k.id, d.end_of_week_net_stock[k.id][week - 1]]));
    const rc = (d) => Object.fromEntries(SKUS.map((k) => [k.id, d.receipts_by_week[k.id][week - 1]]));
    whWait.update({ net: at(wait), receipts: rc(wait) });
    whAlt.update({ net: at(alt), receipts: rc(alt) });
    whAlt.el.querySelector(".wh-title").textContent = accepted ? "K5 diverted" : "K5 diversion refused";
  }

  // ---------- arrival-week distributions ----------
  const dist = $("#arrival-dist");
  if (dist) {
    const L = [["WAIT", "Keep waiting (contracted route)", CB.plan_weeks.WAIT], ["KF", "Divert to Khor Fakkan, then truck", CB.plan_weeks.KF], ["AIR", "Air freight (separately bought stock)", CB.plan_weeks.AIR]];
    dist.replaceChildren(...L.map(([k, name, plan]) => el("div", { class: "dist" },
      el("h4", {}, name), el("p", { class: "t-small" }, `Planned arrival: week ${plan}. Assumed chance of each arrival week:`),
      el("ul", { class: "dist-bars" }, CB.distributions[k].map((d) => el("li", { class: d.week === plan ? "is-plan" : "" },
        el("span", { class: "t-mono" }, `Wk ${d.week}${d.week >= 9 ? "+" : ""}`),
        el("span", { class: "dist-bar", role: "img", "aria-label": `${Math.round(d.p * 100)}% chance, week ${d.week}` }, el("i", { style: `width:${d.p * 100}%` })),
        el("span", { class: "t-mono t-small" }, fmt.pct0(d.p))))))));
  }

  setAcc(true); renderShelves();
}
