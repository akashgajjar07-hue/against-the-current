// The Consequence Engine and the day-by-day shelf demonstration.
// ONE shared scenario state (chosen boxes, carrier answer, week). Every number is looked up from
// site/data/teaching/illustrative_k5.json (deterministic, DERIVED). Nothing is recomputed here and animation never changes a result.
import { load, $, el, fmt, table } from "./util.js";
import { containerSVG } from "./container-art.js";
import { warehouse, SKUS, capsFrom, scaleNote } from "./warehouse.js";

const NAMES = { A_drill: "drill kits", B_adhes: "bags of tile adhesive", C_LED: "LED panels" };
const SHORT = { A_drill: "Drill kits", B_adhes: "Tile adhesive", C_LED: "LED panels" };
const reduced = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const key = (ids) => [...ids].sort().join("+");
const contents = (c) => Object.entries(c.contents).map(([s, q]) => `${fmt.int(q)} ${NAMES[s]}`).join(" + ");
const WEEKS = 8;

/** Pure data selection: which verified scenario does this state describe? */
export function pickScenario(D, sel, refused) {
  const base = D.baseline_no_discretionary_diversion;
  const baseEntry = { ids: [], ...base, modelled_cost_avoided: 0 };
  const entry = sel.length === 0 ? baseEntry : sel.length === 1 ? D.singles.find((s) => s.ids[0] === sel[0]) : D.pairs.find((p) => key(p.ids) === key(sel));
  if (!entry) throw new Error(`no scenario for ${sel.join("+")}`);
  if (sel.length === 0 || refused === "none") return { data: entry, cancelled: [] };
  if (refused === "all") return { data: { ...baseEntry, ids: entry.ids }, cancelled: [...sel] };
  const w = entry.if_requests_refused.find((x) => x.refused_group === refused);
  if (!w) return { data: entry, cancelled: [] };
  return { data: { ...entry, ...w, ids: entry.ids }, cancelled: w.requests_cancelled };
}

// ===================================================================================================
// Daily demonstration: constant average demand, no arrivals. NOT the eight-week case.
// ===================================================================================================
export async function initDayDemo() {
  const root = $("#warehouse-day");
  if (!root) return;
  const D = (await load("teaching/illustrative_k5.json")).data;
  const sk = D.assumptions.skus;
  const open = Object.fromEntries(SKUS.map((k) => [k.id, sk[k.id].on_hand]));
  const perDay = Object.fromEntries(SKUS.map((k) => [k.id, sk[k.id].weekly_demand / 7]));
  const outDay = Object.fromEntries(SKUS.map((k) => [k.id, open[k.id] / perDay[k.id]]));
  const wh = warehouse({ title: "The importer's warehouse", tag: "Daily demonstration", caps: open });
  let day = 0;
  const label = el("output", { class: "day-out t-num", for: "day-range" });
  const range = el("input", { id: "day-range", type: "range", min: "0", max: "21", step: "1", value: "0", "aria-valuetext": "Day 0", oninput: () => { halt(); set(+range.value); } });
  let timer = 0;
  const playBtn = el("button", { class: "btn btn-primary btn-sm", type: "button", id: "day-play", "aria-pressed": "false", onclick: () => (timer ? halt() : run()) }, "Play");
  function halt() { clearInterval(timer); timer = 0; playBtn.textContent = "Play"; playBtn.setAttribute("aria-pressed", "false"); }
  function run() {
    if (day >= 21) set(0);
    playBtn.textContent = "Pause"; playBtn.setAttribute("aria-pressed", "true");
    timer = setInterval(() => { set(day + 1); if (day >= 21) halt(); }, 500);
  }
  const marks = el("div", { class: "day-marks" }, [
    ["Day 0", 0], [`Day ${Math.floor(outDay.A_drill)}`, Math.floor(outDay.A_drill)], ["Day 17", 17], ["Day 21", 21],
  ].map(([t, d]) => el("button", { class: "btn btn-secondary btn-sm", type: "button", "data-day": d, onclick: () => { halt(); set(d); } }, t)));
  const facts = el("ul", { class: "day-facts" },
    el("li", {}, el("strong", {}, "Drill kits and LED panels"), ` run out after about ${fmt.one(outDay.A_drill)} days. They are the first to go.`),
    el("li", {}, el("strong", {}, "Tile adhesive"), ` lasts longer: it still has ${fmt.int(open.B_adhes - perDay.B_adhes * 17)} bags left on day 17.`));
  root.replaceChildren(
    el("div", { class: "day-layout" },
      el("div", { class: "day-stage" }, wh.el, el("p", { class: "wh-foot t-small t-muted" }, scaleNote(open))),
      el("div", { class: "day-side" },
        el("p", { class: "day-q" }, "Slide through the days. What is left on the shelves?"),
        el("div", { class: "day-ctl" }, el("label", { for: "day-range" }, "Day"), range, label),
        el("div", { class: "day-play" }, playBtn, el("button", { class: "btn btn-secondary btn-sm", type: "button", id: "day-reset", onclick: () => { halt(); set(0); } }, "Reset")),
        marks, facts,
        el("p", { class: "t-small t-muted" }, "This example assumes customers buy the same amount every day and no new stock arrives. It is a simple first look. The eight-week case further down uses planned arrival dates and is a different calculation."))));
  function set(d) {
    day = d; range.value = String(d);
    range.setAttribute("aria-valuetext", `Day ${d}`);
    label.textContent = `Day ${d}`;
    const net = Object.fromEntries(SKUS.map((k) => [k.id, open[k.id] - perDay[k.id] * d]));
    wh.update({ net });
    marks.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(+b.dataset.day === d)));
  }
  set(0);
}

// ===================================================================================================
// Consequence Engine
// ===================================================================================================
export async function initEngine() {
  const root = $("#twoslot");
  if (!root) return;
  const doc = await load("teaching/illustrative_k5.json");
  const D = doc.data;
  const base = D.baseline_no_discretionary_diversion;
  const byId = Object.fromEntries(D.containers.map((c) => [c.id, c]));
  const named = Object.fromEntries(D.named_plans.map((n) => [n.policy_id, n]));
  const free = D.assumptions.truck_slots.discretionary;
  const PW = D.assumptions.arrivals.planned_weeks;
  const maxAvoid = D.best_pairs.modelled_cost_avoided;
  const open = Object.fromEntries(SKUS.map((k) => [k.id, D.assumptions.skus[k.id].on_hand]));
  const caps = capsFrom(D);
  // the playback controls stick just below the sticky site header
  const setHdr = () => document.documentElement.style.setProperty("--hdr", `${$(".masthead")?.offsetHeight || 0}px`);
  setHdr(); window.addEventListener("resize", setHdr);
  const S = { sel: [], refused: "none", week: 0, playing: false };
  let timer = null;

  // ---------- choose boxes, grouped by ship ----------
  const vessels = [];
  for (const c of D.containers.filter((x) => x.status === "selectable")) {
    let v = vessels.find((x) => x.id === c.vessel);
    if (!v) vessels.push(v = { id: c.vessel, label: c.state_label, boxes: [] });
    v.boxes.push(c);
  }
  const cards = new Map();
  const shipList = el("ul", { class: "eng-ships" }, vessels.map((v) => el("li", { class: "eng-ship" },
    el("div", { class: "eng-ship-head" },
      el("span", { class: "eng-ship-id t-mono" }, `Ship ${v.id}`),
      el("span", { class: "eng-ship-state" }, v.label),
      v.boxes.length > 1 ? el("span", { class: "eng-ship-note" }, `${v.boxes.map((b) => b.id).join(" and ")} share this ship, so one carrier answer covers both.`) : ""),
    el("div", { class: "eng-boxes" }, v.boxes.map((c) => {
      const b = el("button", { class: "eng-box", type: "button", "aria-pressed": "false", "data-id": c.id, onclick: () => toggle(c.id) },
        el("span", { class: "eng-tok", html: containerSVG({ skin: "neutral", plate: c.id }) }),
        el("span", { class: "eng-box-id" }, c.id),
        el("span", { class: "eng-box-what" }, contents(c)),
        el("span", { class: "eng-box-state", "data-state": "" }, "Request a diversion"));
      cards.set(c.id, b);
      return b;
    })))));
  // ---------- already decided (fixed movements): arrival weeks come from the export's "arrivals" ----------
  const fixedWeek = (id) => base.arrivals.find((a) => a.id === id).arrival_week;
  const FIXED_BADGE = { K7: "Carrier’s decision", K6: "Arriving normally" };
  const FIXED_TEXT = { K7: "The carrier is unloading it at Khor Fakkan. It already uses truck slot 1.", K6: "Already inside the Gulf. It stays on its contracted route." };
  const fixed = el("div", { class: "eng-fixed" },
    el("h4", {}, "Already decided — not your choice"),
    el("p", { class: "fix-note" }, `These two boxes are already on their way. They still deliver stock in ${[...new Set(["K6", "K7"].map(fixedWeek))].map((w) => `week ${w}`).join(" and ")}, but you can’t change them.`),
    el("ul", {}, ["K7", "K6"].map((id) => el("li", { id: `fix-${id}`, class: "fix-card", "data-id": id, "data-week": fixedWeek(id) },
      el("span", { class: "eng-tok eng-tok-sm", html: containerSVG({ skin: "fixed", plate: id }) }),
      el("div", {},
        el("p", { class: "fix-head" }, el("strong", {}, id), el("span", { class: "fix-badge" }, FIXED_BADGE[id])),
        el("p", {}, FIXED_TEXT[id]),
        el("p", { class: "fix-what" }, `${contents(byId[id])} · arrives week ${fixedWeek(id)}`))))));

  // ---------- truck slots ----------
  const bays = el("ol", { class: "eng-bays", "aria-label": `${D.assumptions.truck_slots.total} truck slots at the east-coast port` });
  const left = el("strong", { id: "ts-left" }, String(free));
  const status = el("p", { class: "eng-status", role: "status", "aria-live": "polite" }, `Nothing chosen yet. You can request up to ${free} diversions.`);
  const resetBtn = el("button", { class: "btn btn-secondary btn-sm", type: "button", onclick: () => reset() }, "Reset");

  // ---------- carrier answer ----------
  const ans = el("div", { class: "eng-answer", role: "group", "aria-label": "What does the carrier say?" });

  // ---------- timeline ----------
  const tlRows = D.containers.map((c) => el("li", { class: "tl-row", "data-id": c.id },
    el("span", { class: "tl-name" }, el("strong", {}, c.id), el("span", { class: "tl-ship t-mono" }, c.vessel), el("span", { class: "tl-state" })),
    el("span", { class: "tl-track" }, el("span", { class: "tl-chip", "data-id": c.id }, c.id))));
  const tlHead = el("div", { class: "tl-head", "aria-hidden": "true" }, el("span", {}), el("span", { class: "tl-weeks" }, Array.from({ length: WEEKS }, (_, i) => el("span", {}, `W${i + 1}`))));
  const timeline = el("div", { class: "tl-wrap" }, tlHead, el("ol", { class: "tl-rows" }, tlRows), el("span", { class: "tl-now", "aria-hidden": "true" }),
    el("ul", { class: "tl-legend", "aria-label": "Key" }, el("li", {}, el("i"), "Original route"), el("li", { class: "l-div" }, el("i"), "Diverted"), el("li", { class: "l-fix" }, el("i"), "Fixed (K6, K7): arrives in every scenario"), el("li", { class: "l-ref" }, el("i"), "Refused"), el("li", { class: "l-land" }, el("i"), "Arrived")));

  // ---------- week control ----------
  const wk = el("output", { class: "wk-out", for: "wk-range" });
  const wkRange = el("input", { id: "wk-range", type: "range", min: "0", max: String(WEEKS), step: "1", value: String(S.week), oninput: () => setWeek(+wkRange.value) });
  const wkBack = el("button", { class: "btn btn-secondary btn-sm", type: "button", onclick: () => { stop(); setWeek(S.week - 1); } }, "Back");
  const wkNext = el("button", { class: "btn btn-secondary btn-sm", type: "button", onclick: () => { stop(); setWeek(S.week + 1); } }, "Next week");
  const wkPlay = el("button", { class: "btn btn-primary btn-sm", type: "button", "aria-pressed": "false", onclick: () => (S.playing ? stop() : play()) }, "Play");

  // ---------- two warehouses ----------
  const say4 = el("p", { class: "wk-say", id: "wk-say", "aria-live": "polite" });
  const whBase = warehouse({ title: "Original plan", tag: "No additional diversions", compact: true, caps });
  const whYou = warehouse({ title: "Your plan", tag: "", compact: true, caps });
  const whs = el("div", { class: "eng-whs", "data-show": "you" }, whBase.el, whYou.el);
  const planToggle = el("div", { class: "plan-toggle", role: "group", "aria-label": "Which plan's shelves to show" },
    [["base", "Original"], ["you", "Yours"]].map(([v, t]) => el("button", { class: "btn btn-secondary btn-sm", type: "button", "data-plan": v, "aria-pressed": String(v === "you"), onclick: () => {
      whs.dataset.show = v;
      planToggle.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.plan === v)));
    } }, t)));
  const costs = el("div", { class: "eng-costs" });
  const why = el("div", { class: "eng-why" });

  root.replaceChildren(
    el("div", { class: "eng-top" },
      el("section", { class: "eng-pick", "aria-labelledby": "eng-pick-h" },
        el("h3", { id: "eng-pick-h", class: "eng-h" }, "1. Choose boxes to divert"),
        shipList),
      el("section", { class: "eng-slots", "aria-labelledby": "eng-slots-h" },
        el("h3", { id: "eng-slots-h", class: "eng-h" }, "2. Fill the truck slots"),
        el("p", { class: "eng-count" }, left, ` of ${free} free slots left`),
        bays,
        fixed,
        el("div", { class: "eng-actions" }, resetBtn),
        status,
        el("h3", { class: "eng-h eng-h2" }, "3. Ask the carrier"),
        ans)),
    el("section", { class: "eng-run", "aria-labelledby": "eng-run-h" },
      el("div", { class: "playback" },
        el("div", { class: "wk-bar" },
          el("h3", { id: "eng-run-h", class: "eng-h" }, "4. Watch the weeks"),
          el("div", { class: "wk-ctl" }, wkBack, el("div", { class: "wk-slide" }, el("label", { for: "wk-range", class: "wk-l" }, "Week"), wkRange, wk), wkNext, wkPlay)),
        say4,
        timeline,
        planToggle,
        whs,
        el("p", { class: "wh-foot t-small t-muted" }, `Each week, arrivals land first and then customers buy. ${scaleNote(caps)}`))),
    el("section", { class: "eng-result", "aria-labelledby": "eng-res-h" },
      el("h3", { id: "eng-res-h", class: "eng-h" }, "5. See the consequences"),
      el("div", { class: "eng-result-grid" }, costs, why)));

  // ---------- interaction ----------
  function toggle(id) {
    const i = S.sel.indexOf(id);
    if (i >= 0) { S.sel.splice(i, 1); say(`${id} removed. ${free - S.sel.length} slot${free - S.sel.length === 1 ? "" : "s"} free.`); }
    else if (S.sel.length >= free) { say("Both slots are full. Select a chosen box to remove it, or press Reset."); nudge(); return; }
    else { S.sel.push(id); say(`${id} requested. ${free - S.sel.length === 0 ? "All free slots are used." : "One slot is still free."}`); }
    S.refused = "none"; stop(); S.week = 0;
    render(id);
  }
  function reset() { S.sel = []; S.refused = "none"; stop(); S.week = 0; say(`Cleared. You can request up to ${free} diversions.`); render(); }
  function say(t) { status.textContent = t; }
  function nudge() { if (reduced()) return; bays.classList.remove("is-nudge"); void bays.offsetWidth; bays.classList.add("is-nudge"); }
  function setWeek(w) { S.week = Math.max(0, Math.min(WEEKS, w)); if (S.week === WEEKS) stop(); renderWeek(); }
  function play() {
    if (S.week >= WEEKS) S.week = 0;
    S.playing = true; wkPlay.textContent = "Pause"; wkPlay.setAttribute("aria-pressed", "true");
    timer = setInterval(() => setWeek(S.week + 1), reduced() ? 900 : 1100);
    renderWeek();
    // bring the whole playback on screen
    root.querySelector(".playback").scrollIntoView({ block: "start", behavior: reduced() ? "auto" : "smooth" });
  }
  function stop() { S.playing = false; clearInterval(timer); wkPlay.textContent = "Play"; wkPlay.setAttribute("aria-pressed", "false"); }

  // ---------- derived view of the state ----------
  function arrivalWeek(c) {
    if (c.status === "fixed") return PW[c.fixed_option === "KF" ? "KF" : "INGULF"];
    const chosen = S.sel.includes(c.id), cancelled = scen().cancelled.includes(c.id);
    return chosen && !cancelled ? PW.KF : PW.WAIT;
  }
  let _scen = null;
  const scen = () => (_scen ||= pickScenario(D, S.sel, S.refused));

  function render(flyId) {
    _scen = null;
    // refusal options depend on the chosen boxes
    const groups = [...new Set(S.sel.map((i) => byId[i].refusal_group))];
    const opts = [["none", "Every request accepted"], ...groups.map((g) => [g, `${g} says no`]), ...(groups.length > 1 ? [["all", "Every request refused"]] : [])];
    if (S.sel.length && !opts.some((o) => o[0] === S.refused)) S.refused = "none";
    ans.replaceChildren(...(S.sel.length ? opts.map(([v, t]) => el("button", { class: "btn btn-secondary btn-sm", type: "button", "aria-pressed": String(S.refused === v), onclick: () => { S.refused = v; stop(); S.week = 0; render(); } }, t))
      : [el("p", { class: "t-small t-muted" }, "Choose a box first. Then you can ask what happens if its carrier refuses.")]));
    left.textContent = String(free - S.sel.length);
    for (const [id, b] of cards) {
      const on = S.sel.includes(id), gone = on && scen().cancelled.includes(id);
      b.setAttribute("aria-pressed", String(on));
      b.classList.toggle("is-refused", gone);
      b.querySelector(".eng-tok").innerHTML = containerSVG({ skin: on && !gone ? "orange" : "neutral", plate: id });
      b.querySelector("[data-state]").textContent = gone ? "Carrier said no: stays on its ship" : on ? "Requested · select again to undo" : "Request a diversion";
    }
    bays.replaceChildren(
      el("li", { class: "eng-bay is-fixed" }, el("span", { class: "eng-bay-n t-mono" }, "Slot 1"),
        el("span", { class: "eng-bay-t" }, "Already used by ", el("a", { href: "#fix-K7" }, "K7"), " (below)")),
      ...Array.from({ length: free }, (_, i) => {
        const id = S.sel[i], gone = id && scen().cancelled.includes(id);
        return el("li", { class: `eng-bay ${id ? (gone ? "is-refused" : "is-filled") : "is-free"}${id && id === flyId ? " is-new" : ""}` },
          el("span", { class: "eng-bay-n t-mono" }, `Slot ${i + 2}`),
          id ? el("span", { class: "eng-tok eng-tok-sm", html: containerSVG({ skin: gone ? "neutral" : "orange", plate: id }) }) : el("span", { class: "eng-tok eng-tok-sm eng-empty", "aria-hidden": "true" }),
          el("span", { class: "eng-bay-t" }, id ? [el("strong", {}, id), gone ? " · refused, slot unused" : ` · ${contents(byId[id])}`] : [el("strong", {}, "Free"), " · your choice"]));
      }));
    renderWeek();
    renderResult();
  }

  function stockAt(data, w) {
    return Object.fromEntries(SKUS.map((k) => [k.id, w === 0 ? open[k.id] : data.end_of_week_net_stock[k.id][w - 1]]));
  }
  function receiptsAt(data, w) {
    return w === 0 ? {} : Object.fromEntries(SKUS.map((k) => [k.id, data.receipts_by_week[k.id][w - 1]]));
  }
  function renderWeek() {
    wkRange.value = String(S.week);
    wk.textContent = S.week === 0 ? "start" : `week ${S.week} of ${WEEKS}`;
    wkRange.setAttribute("aria-valuetext", S.week === 0 ? "Start" : `Week ${S.week}`);
    const { data } = scen();
    whBase.update({ net: stockAt(base, S.week), receipts: receiptsAt(base, S.week) });
    whYou.update({ net: stockAt(data, S.week), receipts: receiptsAt(data, S.week) });
    // timeline chips: slide to their planned week; solid once landed
    timeline.style.setProperty("--now", String(S.week));
    for (const c of D.containers) {
      const chip = timeline.querySelector(`.tl-chip[data-id="${c.id}"]`);
      const w = arrivalWeek(c), chosen = S.sel.includes(c.id), gone = scen().cancelled.includes(c.id);
      chip.style.setProperty("--w", String(w));
      chip.classList.toggle("is-landed", w <= S.week && S.week > 0);
      chip.classList.toggle("is-chosen", chosen && !gone);
      chip.classList.toggle("is-refused", gone);
      chip.classList.toggle("is-fixed", c.status === "fixed");
      chip.classList.toggle("is-arriving", w === S.week && S.week > 0);
      const stateText = gone ? "Refused" : chosen ? "Diverted" : c.status === "fixed" ? "Fixed delivery" : "Original";
      chip.closest(".tl-row").querySelector(".tl-state").textContent = stateText;
      if (stateText === "Fixed delivery") chip.closest(".tl-row").querySelector(".tl-state").append(el("span", { class: "tl-when" }, ` · arrives week ${w}`));
      chip.closest(".tl-row").classList.toggle("is-diverted", chosen && !gone);
      chip.closest(".tl-row").classList.toggle("is-fixed", c.status === "fixed");
      chip.closest(".tl-row").classList.toggle("is-arriving", w === S.week && S.week > 0);
      chip.title = `${c.id}: ${gone ? "refused, waits" : chosen ? "diverted" : c.status === "fixed" ? "fixed" : "waits"}, planned week ${w}`;
      chip.setAttribute("aria-label", chip.title);
    }
    const sentence = weekSentence();
    if (say4.textContent !== sentence) say4.textContent = sentence;
    const yourLanded = D.containers.filter((c) => arrivalWeek(c) <= S.week && S.week > 0).map((c) => c.id);
    timeline.dataset.summary = `Week ${S.week}. Landed so far: ${yourLanded.join(", ") || "none"}.`;
  }

  /** One plain sentence on what the current choice does to arrival weeks, all from the state and the export. */
  function weekSentence() {
    const join = (a) => (a.length < 2 ? a.join("") : `${a.slice(0, -1).join(", ")} and ${a.at(-1)}`);
    const boxes = D.containers.filter((c) => c.status === "selectable").map((c) => c.id).sort();
    const fixedBoxes = D.containers.filter((c) => c.status === "fixed");
    if (!S.sel.length) return `Nothing diverted: ${boxes[0]}–${boxes.at(-1)} wait for the strait and arrive in week ${PW.WAIT}. ${join(fixedBoxes.map((c) => c.id).sort())} arrive in week ${[...new Set(fixedBoxes.map(arrivalWeek))].join(" and ")} regardless.`;
    const no = [...S.sel].filter((id) => scen().cancelled.includes(id)).sort(), yes = [...S.sel].filter((id) => !no.includes(id)).sort();
    const parts = [];
    if (yes.length) parts.push(`You diverted ${join(yes)}: ${yes.length > 1 ? "they now arrive" : "it now arrives"} in week ${PW.KF} instead of week ${PW.WAIT}.`);
    if (no.length) parts.push(`The carrier said no to ${join(no)}: ${no.length > 1 ? "they still arrive" : "it still arrives"} in week ${PW.WAIT}.`);
    return parts.join(" ");
  }

  const kpiTotal = (d) => d.components.transport + d.components.holding + d.components.shortage_penalty;
  function costBar(name, d, scale) {
    const seg = (cls, v, lbl) => el("i", { class: `cb-${cls}`, style: `width:${v / scale * 100}%`, title: `${lbl}: AED ${fmt.int(v)}` });
    return el("div", { class: "cb" },
      el("p", { class: "cb-name" }, name, el("strong", { class: "t-num" }, `AED ${fmt.int(kpiTotal(d))}`)),
      el("div", { class: "cb-bar", role: "img", "aria-label": `${name}: transport ${fmt.int(d.components.transport)}, storage ${fmt.int(d.components.holding)}, shortage penalty ${fmt.int(d.components.shortage_penalty)}` },
        seg("t", d.components.transport, "Transport"), seg("h", d.components.holding, "Storage"), seg("s", d.components.shortage_penalty, "Shortage penalty")));
  }
  function firstShort(data, s) {
    const i = data.end_of_week_net_stock[s].findIndex((x) => x < 0);
    return i < 0 ? null : i + 1;
  }
  function renderResult() {
    const { data, cancelled } = scen();
    const scale = Math.max(kpiTotal(base), kpiTotal(data));
    const avoided = base.modelled_cost - data.modelled_cost;
    const dT = data.components.transport - base.components.transport;
    costs.replaceChildren(
      el("p", { class: "eng-big-l" }, "Modelled cost avoided"),
      el("p", { class: "eng-big t-num" }, fmt.int(avoided), el("span", { class: "eng-big-u" }, " AED")),
      el("p", { class: "eng-big-n" }, S.sel.length === 0 ? "You have not diverted anything, so there is nothing to compare yet."
        : avoided === 0 ? "Nothing is avoided: every request was refused, so the plan is the same as waiting."
          : "Compared with waiting with everything. A model score for a fictional importer, not cash saved."),
      costBar("Original plan", base, scale), costBar("Your plan", data, scale),
      el("ul", { class: "cb-key", "aria-hidden": "true" }, el("li", { class: "k-t" }, "Transport"), el("li", { class: "k-h" }, "Storage"), el("li", { class: "k-s" }, "Shortage penalty")),
      el("p", { class: "t-small" }, el("strong", {}, "Extra spend on transport: "), `${dT >= 0 ? "AED " : "−AED "}${fmt.int(Math.abs(dT))}. `,
        "This is the only money the plan actually spends. Storage and the shortage penalty are assumed model costs."));

    const nodes = [];
    // plain-language consequences straight from the verified numbers
    nodes.push(el("h4", {}, "What changes on the shelves"));
    nodes.push(el("ul", { class: "why-list" }, SKUS.map((k) => {
      const w0 = firstShort(base, k.id), w1 = firstShort(data, k.id);
      const b0 = base.backlog_unit_weeks[k.id], b1 = data.backlog_unit_weeks[k.id];
      const t = (w) => (w ? `week ${w}` : "never in the eight weeks");
      return el("li", {}, el("strong", {}, SHORT[k.id]), `: first runs short in ${t(w0)} (original) and ${t(w1)} (yours). Customers waiting, counted in unit-weeks: ${fmt.int(b0)} → ${fmt.int(b1)}.`);
    })));
    // what the carrier's answer means
    if (S.sel.length) {
      const groups = [...new Set(S.sel.map((i) => byId[i].refusal_group))];
      nodes.push(el("h4", {}, groups.length === 1 && S.sel.length === 2 ? "Same ship: all your eggs in one basket" : "Why the ship matters"));
      nodes.push(el("p", {}, groups.length === 1 && S.sel.length === 2
        ? `${S.sel.join(" and ")} are both on ${groups[0]}. In this study one carrier answer covers a whole ship, so one refusal cancels both requests.`
        : S.sel.length === 2 ? `${S.sel.join(" and ")} are on different ships, so one refusal cannot cancel both. Spreading the boxes across ships lowers that exposure.`
          : `${S.sel[0]} is on ${byId[S.sel[0]].vessel}. If that carrier says no, the box stays on its ship and waits.`));
      if (cancelled.length) nodes.push(el("p", { class: "why-warn" }, `Carrier answer: ${cancelled.join(" and ")} stayed on the original route, so the plan keeps only part of its benefit.`));
    }
    if (S.sel.length === 2) nodes.push(rulesBlock(key(S.sel)));
    nodes.push(el("details", { class: "research" }, el("summary", {}, "See all ten pairs and how this was calculated"), pairsTable()));
    why.replaceChildren(...nodes);
  }

  function rulesBlock(k) {
    const p = D.pairs.find((x) => key(x.ids) === k);
    const tops = D.pairs.filter((x) => x.modelled_cost_avoided === maxAvoid).map((x) => x.ids.join(" + "));
    const row = (label, n) => el("li", { class: key(n.pair) === k ? "is-you" : "" }, el("span", {}, label), el("span", { class: "t-mono" }, n.pair.join(" + ")),
      el("span", { class: "t-num" }, fmt.int(n.modelled_cost_avoided_in_exercise)));
    return el("div", { class: "eng-rules" },
      el("h4", {}, "How the planning rules chose"),
      el("p", {}, `Your pair: ${fmt.int(p.modelled_cost_avoided)} AED avoided. `, p.modelled_cost_avoided === maxAvoid ? `That ties for the highest of all ten pairs (${tops.join(" and ")}).` : `The highest is ${fmt.int(maxAvoid)} (${tops.join(" and ")}), ${fmt.int(maxAvoid - p.modelled_cost_avoided)} more.`),
      el("ul", { class: "rules-list" },
        row("Days-of-cover rule", named.P2), row("Stronger simple rule", named["P2+"]), row("Optimiser (average cost)", named.P5)),
      el("p", { class: "t-small t-muted" }, `The stronger rule already picks a top pair, so you do not need an optimiser to find it. These are modelled rules, not tested human planners. The best pairs are a near-tie that depends on assumed penalties.`));
  }

  function pairsTable() {
    const tbl = el("table", { class: "data-table" });
    table(tbl, [
      { key: "pair", label: "Pair" }, { key: "ship", label: "Same ship?" },
      { key: "cost", label: "Modelled cost", num: true }, { key: "avoid", label: "Avoided", num: true },
      { key: "t", label: "Transport", num: true }, { key: "h", label: "Storage", num: true }, { key: "s", label: "Shortage penalty", num: true },
    ], [...D.pairs].sort((a, b) => b.modelled_cost_avoided - a.modelled_cost_avoided).map((q) => ({
      pair: q.ids.join(" + "), ship: q.shared_refusal_group ? "yes" : "no",
      cost: fmt.int(q.modelled_cost), avoid: fmt.int(q.modelled_cost_avoided),
      t: fmt.int(q.components.transport), h: fmt.int(q.components.holding), s: fmt.int(q.components.shortage_penalty),
    })), "All ten pairs, every request accepted (AED, eight weeks)");
    return el("div", {},
      el("div", { class: "table-scroll", tabindex: "0", role: "region", "aria-label": "All ten pairs" }, tbl),
      el("p", { class: "t-small t-muted" }, `Baseline: AED ${fmt.int(base.modelled_cost)} = transport ${fmt.int(base.components.transport)} + storage ${fmt.int(base.components.holding)} + shortage penalty ${fmt.int(base.components.shortage_penalty)}. Weekly average demand, planned arrival weeks (${D.assumptions.arrivals.note}), no air freight, no random draws. Generated by ${doc.meta.generator}; protocol SHA-256 ${doc.meta.protocol_sha256.slice(0, 12)}…`));
  }

  render();
}
