// The graphical warehouse: three shelving bays (drill kits, tile adhesive, LED panels).
// Pure presentation. It is handed stock numbers that come from verified data (teaching export or the day demonstration)
// and never computes an outcome itself. The shelf is drawn PROPORTIONALLY: the number of products on a bay is
// round(stock / full-bay quantity x 30). The full-bay quantity is printed under every bay and the exact stock is always in text.
import { el, fmt } from "./util.js";

export const SKUS = [
  { id: "A_drill", name: "Drill kits", kind: "drill", cols: 5, tiers: 2 },
  { id: "B_adhes", name: "Tile adhesive", kind: "adhesive", cols: 5, tiers: 2 },
  { id: "C_LED", name: "LED panels", kind: "led", cols: 10, tiers: 1 },
];
const LEVELS = 3, SLOTS = 30;           // every bay holds 30 products at full scale
const W = 220, H = 204, BEAM_TOP = [62, 118, 174]; // shelf beam y positions (top of the beam), bottom level last

/** A shared "full bay" quantity per product, from the largest stock any scenario shows (rounded up to a tidy number). */
export function capsFrom(D) {
  const out = {};
  for (const k of SKUS) {
    const all = [D.assumptions.skus[k.id].on_hand];
    for (const s of [D.baseline_no_discretionary_diversion, ...D.singles, ...D.pairs]) all.push(...s.end_of_week_net_stock[k.id]);
    const step = k.id === "B_adhes" ? 500 : 100;
    out[k.id] = Math.ceil(Math.max(...all) / step) * step;
  }
  return out;
}

// ---- products (front elevation with lit top and shaded side facets; flat fills) ----------------------------------
function drill(x, y) {
  return `<g class="wh-p"><polygon points="${x},${y - 17} ${x + 4},${y - 21} ${x + 35},${y - 21} ${x + 32},${y - 17}" fill="#79BAD4"/>
  <polygon points="${x + 32},${y - 17} ${x + 35},${y - 21} ${x + 35},${y - 4} ${x + 32},${y}" fill="#1F5F7D"/>
  <rect x="${x}" y="${y - 17}" width="32" height="17" fill="#2F86AC"/><rect x="${x}" y="${y - 5}" width="32" height="2.4" fill="#F97316"/>
  <rect x="${x + 11}" y="${y - 24}" width="11" height="3.6" fill="#123746"/><rect x="${x + 5}" y="${y - 12}" width="5" height="3.5" fill="#EAF5F9"/><rect x="${x + 22}" y="${y - 12}" width="5" height="3.5" fill="#EAF5F9"/>
  <rect class="wh-halo" x="${x - 1.5}" y="${y - 25.5}" width="38" height="27.5" fill="none" stroke="#F97316" stroke-width="1.6"/></g>`;
}
function adhesive(x, y) {
  return `<g class="wh-p"><path d="M${x},${y - 19} Q${x + 16},${y - 24} ${x + 32},${y - 19} L${x + 31},${y - 2} Q${x + 16},${y + 1} ${x + 1},${y - 2}Z" fill="#EFE2C8"/>
  <path d="M${x + 25},${y - 21} Q${x + 29},${y - 21} ${x + 32},${y - 19} L${x + 31},${y - 2} Q${x + 28},${y - 1} ${x + 24},${y}Z" fill="#CDB98F"/>
  <rect x="${x + 1}" y="${y - 14}" width="30" height="8" fill="#007C83"/><rect x="${x + 5}" y="${y - 11.5}" width="12" height="1.8" fill="#fff"/><rect x="${x + 5}" y="${y - 8.6}" width="7" height="1.4" fill="#BFE6E8"/>
  <path d="M${x + 2},${y - 18} Q${x + 14},${y - 22} ${x + 22},${y - 20.5}" stroke="#fff" stroke-width="1.2" fill="none" opacity=".8"/>
  <rect class="wh-halo" x="${x - 1.5}" y="${y - 25}" width="36" height="28" fill="none" stroke="#F97316" stroke-width="1.6"/></g>`;
}
function led(x, y) {
  return `<g class="wh-p"><polygon points="${x + 12},${y - 40} ${x + 15},${y - 43} ${x + 15},${y - 3} ${x + 12},${y}" fill="#8FAEBD"/>
  <rect x="${x}" y="${y - 40}" width="12" height="40" fill="#F7FBFD" stroke="#9FB9C6" stroke-width=".8"/>
  <rect x="${x + 1.6}" y="${y - 38}" width="8.8" height="27" fill="#FFF0BE"/><path d="M${x + 6},${y - 38}v27M${x + 1.6},${y - 24.5}h8.8" stroke="#E7CE82" stroke-width=".7"/>
  <rect x="${x + 4}" y="${y - 7}" width="4" height="2" fill="#123746"/>
  <rect class="wh-halo" x="${x - 1.5}" y="${y - 44.5}" width="19" height="47" fill="none" stroke="#F97316" stroke-width="1.6"/></g>`;
}
const DRAW = { drill, adhesive, led };

/** The static structure of one bay: back wall, light, floor, steel uprights and orange beams. Never changes. */
function structure() {
  let s = `<rect x="10" y="4" width="${W - 20}" height="${H - 24}" fill="#E4EEF3"/>
  <polygon points="10,4 112,4 62,${H - 20} 10,${H - 20}" fill="#EEF5F8"/>`;
  for (const y of BEAM_TOP) s += `<rect x="10" y="${y + 6}" width="${W - 20}" height="3" fill="#C8D9E1"/>`; // shadow under each beam
  s += `<rect x="4" y="2" width="8" height="${H - 14}" fill="#123746"/><rect x="${W - 12}" y="2" width="8" height="${H - 14}" fill="#123746"/>
  <rect x="9" y="2" width="2" height="${H - 14}" fill="#2E6A82"/><rect x="${W - 12}" y="2" width="2" height="${H - 14}" fill="#2E6A82"/>`;
  for (const y of BEAM_TOP) s += `<rect x="4" y="${y}" width="${W - 8}" height="6" fill="#F97316"/><rect x="4" y="${y}" width="${W - 8}" height="1.6" fill="#FDB87A"/><rect x="4" y="${y + 4.4}" width="${W - 8}" height="1.6" fill="#C25A0E"/>`;
  s += `<rect x="0" y="${H - 14}" width="${W}" height="14" fill="#B9CFD9"/><rect x="0" y="${H - 14}" width="${W}" height="2" fill="#D7E5EC"/>`;
  return s;
}

/** Position of the i-th product of a bay: fills level 1 (lowest) first, left to right, lower tier before upper tier. */
function place(k, i) {
  const perLevel = k.cols * k.tiers, level = Math.floor(i / perLevel), r = i % perLevel;
  const tier = Math.floor(r / k.cols), col = r % k.cols;
  const beam = BEAM_TOP[LEVELS - 1 - level];
  const colW = k.kind === "led" ? 18.4 : 37, x0 = k.kind === "led" ? 17 : 18;
  return { x: x0 + col * colW, y: beam - tier * 22 };
}

/** @returns {{el: HTMLElement, update: (s: {net: Record<string,number>, receipts?: Record<string,number>}) => void}} */
export function warehouse({ title, tag = "", compact = false, caps }) {
  const bays = SKUS.map((k) => {
    let items = "";
    for (let i = 0; i < SLOTS; i++) { const p = place(k, i); items += `<g class="wh-i" data-i="${i}">${DRAW[k.kind](p.x, p.y)}</g>`; }
    const svg = `<svg class="wh-shelf" viewBox="0 0 ${W} ${H}" role="presentation" aria-hidden="true" focusable="false">${structure()}${items}</svg>`;
    const qty = el("p", { class: "wh-qty t-num" });
    const sub = el("p", { class: "wh-sub" });
    const wait = el("p", { class: "wh-wait t-num" });
    const scale = el("p", { class: "wh-scale" }, `Drawn to scale: a full bay is ${fmt.int(caps[k.id])}`);
    const node = el("div", { class: "wh-bay", "data-sku": k.id },
      el("h4", { class: "wh-name" }, k.name), el("div", { class: "wh-shelf-wrap", html: svg }), qty, sub, wait, scale);
    return { k, node, qty, sub, wait };
  });
  const head = el("div", { class: "wh-roof" }, el("p", { class: "wh-title" }, title), tag ? el("span", { class: "wh-tag" }, tag) : "");
  const root = el("figure", { class: `wh${compact ? " wh-compact" : ""}`, role: "group", "aria-label": title },
    head, el("div", { class: "wh-bays" }, bays.map((b) => b.node)));

  function update({ net, receipts = {} }) {
    for (const b of bays) {
      const n = net[b.k.id], phys = Math.max(n, 0), owed = Math.max(-n, 0), got = receipts[b.k.id] || 0, cap = caps[b.k.id];
      const count = phys === 0 ? 0 : Math.min(SLOTS, Math.max(1, Math.round((phys / cap) * SLOTS)));
      const fresh = got > 0 && phys > 0 ? Math.min(count, Math.max(1, Math.round((Math.min(got, phys) / cap) * SLOTS))) : 0;
      b.node.querySelectorAll(".wh-i").forEach((g) => {
        const i = +g.dataset.i;
        g.classList.toggle("is-on", i < count);
        g.classList.toggle("is-new", i < count && i >= count - fresh);
      });
      b.node.classList.toggle("is-empty", phys === 0);
      b.node.classList.toggle("is-short", owed > 0);
      b.qty.textContent = `${fmt.int(Math.round(phys))} on shelf`;
      b.sub.textContent = got > 0 ? `+${fmt.int(got)} arrived` : "";
      b.wait.textContent = owed > 0 ? `${fmt.int(Math.round(owed))} orders waiting` : "";
      b.wait.hidden = owed === 0;
      b.sub.hidden = got === 0;
    }
  }
  return { el: root, update };
}
