// Flagship exercise: "Two slots, five boxes". Reads ONLY site/data/teaching/illustrative_k5.json (DERIVED, deterministic).
import { load, $, el, fmt, prov } from "./util.js";
import { box, palette } from "./art.js";

const NAMES = { A_drill: "drill kits", B_adhes: "bags of tile adhesive", C_LED: "LED panels" };
const SHORT = { A_drill: "Drill kits", B_adhes: "Tile adhesive", C_LED: "LED panels" };
const key = (ids) => [...ids].sort().join("+");
const contents = (c) => Object.entries(c.contents).map(([s, q]) => `${fmt.int(q)} ${NAMES[s]}`).join(" + ");

function boxSvg(fill, locked) {
  const svg = `<svg viewBox="-34 -34 68 62" aria-hidden="true" focusable="false">${box(-14, -14, -4, 28, 28, 16, fill, { ribs: 4 })}${locked ? `<line x1="-26" y1="14" x2="26" y2="14" stroke="#181C20" stroke-width="1.2" stroke-dasharray="3 3"/>` : ""}</svg>`;
  return svg;
}

export async function initTwoSlots() {
  const root = $("#twoslot");
  if (!root) return;
  const doc = await load("teaching/illustrative_k5.json");
  const D = doc.data;
  const pairs = new Map(D.pairs.map((p) => [key(p.ids), p]));
  const singles = new Map(D.singles.map((p) => [p.ids[0], p]));
  const base = D.baseline_no_discretionary_diversion;
  const named = Object.fromEntries(D.named_plans.map((n) => [n.policy_id, n]));
  const maxAvoid = D.best_pairs.modelled_cost_avoided;
  let sel = [];
  let revealed = false;
  let refusalView = false;

  const cards = D.containers.map((c) => {
    const selectable = c.status === "selectable";
    const fill = c.id === "K5" ? palette.or : selectable ? "#E9DFC9" : palette.steel;
    const body = [
      el("span", { class: "tsc-art", html: boxSvg(fill, !selectable) }),
      el("span", { class: "tsc-id t-mono" }, c.id),
      el("span", { class: "tsc-what" }, contents(c)),
      el("span", { class: "tsc-ship t-small" }, `Ship ${c.vessel}`),
      !selectable ? el("span", { class: "tsc-lock t-small" }, c.id === "K6"
        ? "Locked: already inside the Gulf, stays on its contracted route."
        : "Locked: the carrier discharges it on the east coast; it already uses 1 of 3 truck slots.") : "",
      selectable ? el("span", { class: "tsc-state t-small", "data-state": c.id }, "Tap to request a diversion") : "",
    ];
    if (!selectable) return el("div", { class: "ts-card is-locked", "data-id": c.id }, body);
    return el("button", { class: "ts-card", type: "button", "aria-pressed": "false", "data-id": c.id, onclick: () => toggle(c.id) }, body);
  });

  const slotRow = el("ol", { class: "ts-slots", "aria-label": "Three truck slots" });
  const status = el("p", { class: "ts-status", role: "status", "aria-live": "polite" });
  const out = el("div", { class: "ts-out", "aria-live": "polite" });
  const reset = el("button", { class: "btn btn-secondary btn-sm", type: "button", onclick: () => { sel = []; revealed = false; refusalView = false; status.textContent = "Selection cleared. Two slots are free."; render(); } }, "Reset");

  root.replaceChildren(
    el("div", { class: "ts-head" },
      el("div", {}, el("p", { class: "ts-count" }, "Truck slots left for you: ", el("strong", { id: "ts-left" }, "2"), " of 2"),
        el("p", { class: "t-small t-muted" }, "Three confirmed truck slots exist. K7 already uses one, so two remain for your choice.")),
      reset),
    slotRow,
    el("div", { class: "ts-cards" }, cards),
    status, out);

  function toggle(id) {
    const i = sel.indexOf(id);
    if (i >= 0) { sel.splice(i, 1); status.textContent = `${id} removed. ${2 - sel.length} slot${2 - sel.length === 1 ? "" : "s"} free.`; }
    else if (sel.length >= 2) { status.textContent = "Both slots are full. Deselect a box to swap it, or press Reset."; return flash(); }
    else { sel.push(id); status.textContent = `${id} placed in a slot. ${2 - sel.length} slot${2 - sel.length === 1 ? "" : "s"} free.`; }
    refusalView = false;
    render();
  }
  function flash() { root.classList.remove("ts-nudge"); void root.offsetWidth; root.classList.add("ts-nudge"); }

  function render() {
    $("#ts-left").textContent = String(2 - sel.length);
    for (const c of cards) if (c.dataset.id && c.tagName === "BUTTON") {
      const on = sel.includes(c.dataset.id);
      c.setAttribute("aria-pressed", String(on));
      c.querySelector("[data-state]").textContent = on ? "Diversion requested (tap to undo)" : "Tap to request a diversion";
    }
    // slots: K7 fixed + two open
    slotRow.replaceChildren(
      el("li", { class: "ts-slot is-fixed" }, el("span", { class: "t-mono" }, "Slot 1"), el("strong", {}, "K7"), el("span", { class: "t-small" }, "fixed by the carrier")),
      ...[0, 1].map((i) => el("li", { class: `ts-slot ${sel[i] ? "is-filled" : ""}` }, el("span", { class: "t-mono" }, `Slot ${i + 2}`),
        el("strong", { class: sel[i] === "K5" ? "is-k5" : "" }, sel[i] || "free"), el("span", { class: "t-small" }, sel[i] ? "diversion requested" : "your choice"))));
    out.replaceChildren(...result());
  }

  function bar(label, avoided, extra, cls = "") {
    return el("li", { class: `ts-row ${cls}` },
      el("span", { class: "ts-row-l" }, label, extra ? el("span", { class: "t-small t-muted" }, extra) : ""),
      el("span", { class: "ts-bar", role: "img", "aria-label": `${fmt.int(avoided)} AED of modelled cost avoided` }, el("i", { style: `width:${Math.max(0, avoided) / maxAvoid * 100}%` })),
      el("span", { class: "ts-row-v t-mono" }, fmt.int(avoided)));
  }

  function result() {
    if (sel.length === 0) return [el("p", { class: "ts-prompt" }, "Pick two boxes to divert to Khor Fakkan. There is no timer and no single right answer to guess; the model scores your choice against waiting with everything.")];
    if (sel.length === 1) {
      const s = singles.get(sel[0]);
      return [el("p", { class: "ts-prompt" }, `${sel[0]} alone avoids AED ${fmt.int(s.modelled_cost_avoided)} of modelled cost. Pick one more box to use your second slot.`)];
    }
    const p = pairs.get(key(sel));
    const cover = named.P2.modelled_cost_avoided_in_exercise;
    const isBest = p.modelled_cost_avoided === maxAvoid;
    const nodes = [];
    nodes.push(el("div", { class: "ts-headline" },
      el("p", { class: "t-kicker" }, `You chose ${p.ids.join(" + ")}`),
      el("p", { class: "ts-big" }, el("span", { class: "t-mono" }, fmt.int(p.modelled_cost_avoided)), " AED of modelled cost avoided"),
      el("p", {}, `Against requesting no diversion at all, the modelled eight-week cost falls from ${fmt.int(base.modelled_cost)} to ${fmt.int(p.modelled_cost)} AED. That score is transport + holding + an assumed shortage penalty. It is `, el("strong", {}, "not cash saved"), "."),
      isBest ? el("p", { class: "ts-badge" }, "Top score among all ten pairs") : el("p", { class: "ts-badge ts-badge-soft" }, `${fmt.int(maxAvoid - p.modelled_cost_avoided)} below the top pair`)));
    // components
    nodes.push(el("div", { class: "ts-shelves" }, el("h4", {}, "What it does to the shelves"),
      el("ul", { class: "ts-short" }, Object.keys(base.backlog_unit_weeks).map((s) => {
        const b0 = base.backlog_unit_weeks[s], b1 = p.backlog_unit_weeks[s];
        return el("li", {}, el("span", {}, SHORT[s]), el("span", { class: "ts-short-bars" }, el("i", { class: "was", style: `width:${b0 / 2500 * 100}%` }), el("i", { class: "now", style: `width:${b1 / 2500 * 100}%` })),
          el("span", { class: "t-mono t-small" }, `${fmt.int(b0)} → ${fmt.int(b1)}`));
      })),
      el("p", { class: "t-small t-muted" }, "Backlog unit-weeks: units waiting at the end of each week, added over weeks 1 to 8 (a unit waiting 3 weeks counts 3). Not a count of orders or customers.")));
    // rule comparison
    nodes.push(el("div", { class: "ts-compare" }, el("h4", {}, "Where your pair sits"),
      el("ul", { class: "ts-rows" },
        bar("Your pair", p.modelled_cost_avoided, p.ids.join(" + "), "is-you"),
        bar("Days-of-cover rule", cover, `modelled rule P2 picks ${named.P2.pair.join(" + ")}`),
        bar("Stronger rule", named["P2+"].modelled_cost_avoided_in_exercise, `modelled rule P2+ picks ${named["P2+"].pair.join(" + ")}`),
        bar("Optimiser", named.P3.modelled_cost_avoided_in_exercise, `P3/P5 pick ${named.P3.pair.join(" + ")}; refusal-aware P5r picks ${named["P5r(0.3,independent)"].pair.join(" + ")}`)),
      el("p", { class: "t-small t-muted" }, `The stronger rule already finds a top pair, so this is not something only an optimiser can do. These are modelled rules and optimisers, not tested human planners. The full policies also buy air freight; this exercise does not.`)));
    // refusal twist
    const shared = p.shared_refusal_group;
    nodes.push(el("div", { class: "ts-twist" },
      el("h4", {}, shared ? "Same ship: one refusal cancels both" : "Different ships: a refusal can only cancel one"),
      el("p", {}, shared ? `${p.ids.join(" and ")} sit on the same ship (${D.containers.find((c) => c.id === p.ids[0]).vessel}). In the model, one carrier decision covers every request on that ship.`
        : `${p.ids.join(" and ")} travel on different ships, so in the model each request is decided separately.`),
      el("button", { class: "btn btn-secondary btn-sm", type: "button", "aria-expanded": String(refusalView), onclick: () => { refusalView = !refusalView; render(); } }, refusalView ? "Hide the refusal what-if" : "What if the carrier says no?"),
      refusalView ? refusalPanel(p) : ""));
    // reveal
    nodes.push(el("div", { class: "ts-reveal" },
      el("button", { class: "btn btn-primary", type: "button", "aria-expanded": String(revealed), onclick: () => { revealed = !revealed; render(); } }, revealed ? "Hide all ten pairs" : "Show all ten pairs"),
      revealed ? el("ul", { class: "ts-rows ts-all" }, D.pairs.map((q) => bar(q.ids.join(" + "), q.modelled_cost_avoided, q.shared_refusal_group ? "same ship" : "", `${key(q.ids) === key(sel) ? "is-you" : ""}`))) : ""));
    return nodes;
  }

  function refusalPanel(p) {
    const items = p.if_requests_refused.map((r) => el("li", { class: "ts-what-if" },
      el("span", { class: "ts-x" }, r.requests_cancelled.map((c) => el("s", {}, c)), " request rejected"),
      el("span", {}, `Ship ${r.refused_group} says no. ${p.ids.filter((c) => !r.requests_cancelled.includes(c)).join(", ") || "Nothing"} still goes ahead.`),
      el("strong", { class: "t-mono" }, `${fmt.int(r.modelled_cost_avoided)} AED avoided`)));
    return el("div", { class: "ts-panel" }, el("ul", {}, items),
      el("p", { class: "t-small t-muted" }, "Deterministic what-ifs, not probabilities. Whether carriers actually refuse, and how often, is not measured here, and the model's ship grouping is an assumption."));
  }

  render();
}
