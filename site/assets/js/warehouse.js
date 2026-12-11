// The graphical warehouse: three shelving bays (drill kits, tile adhesive, LED panels) drawn as an architectural cutaway.
// Pure presentation. It is handed stock numbers that come from verified data (teaching export or the day demonstration)
// and never computes an outcome itself. One pictograph = a fixed number of units, with the exact quantity always in text.
import { el, fmt } from "./util.js";

export const SKUS = [
  { id: "A_drill", name: "Drill kits", per: 50, icon: "drill" },
  { id: "B_adhes", name: "Tile adhesive", per: 250, icon: "adhesive" },
  { id: "C_LED", name: "LED panels", per: 100, icon: "led" },
];
const COLS = 6, ROWS = 3, CAP = COLS * ROWS, PX = 31, PY = 36;
const NS = "http://www.w3.org/2000/svg";

// Front-elevation product pictographs, 20 x 16 units. Flat fills, graphite linework, orange only on the drill case.
const ICONS = {
  drill: `<rect x="1.5" y="3.5" width="17" height="11" fill="#FF5A1F" stroke="#181C20" stroke-width="1.4"/><rect x="1.5" y="8" width="17" height="2.2" fill="#181C20"/><rect x="8" y="1" width="4" height="2.5" fill="#181C20"/><rect x="9" y="6" width="2" height="1.6" fill="#fff"/>`,
  adhesive: `<path d="M3 15.5V4.5l2-3h10l2 3v11z" fill="#D6D2C4" stroke="#181C20" stroke-width="1.4" stroke-linejoin="miter"/><path d="M3 5.5h14" stroke="#181C20" stroke-width="1.1"/><rect x="6" y="8" width="8" height="4.5" fill="#fff" stroke="#181C20" stroke-width="1"/><path d="M7.5 10.2h5" stroke="#181C20" stroke-width="1"/>`,
  led: `<rect x="1.5" y="2.5" width="17" height="12" fill="#fff" stroke="#181C20" stroke-width="1.4"/><rect x="4" y="5" width="12" height="7" fill="#E7E4DA" stroke="#A7B8C2" stroke-width="1"/><path d="M8 5v7M12 5v7" stroke="#A7B8C2" stroke-width=".9"/><rect x="8.5" y="14.5" width="3" height="1.2" fill="#181C20"/>`,
};

function bayFrame() {
  // two shelf levels: graphite uprights, orange beams (as in the supplied warehouse artwork)
  const w = COLS * PX + 14, h = ROWS * PY + 14;
  let s = `<rect x="0" y="0" width="${w}" height="${h}" fill="#EFEDE6"/>`;
  s += `<rect x="0" y="0" width="4" height="${h}" fill="#2A3036"/><rect x="${w - 4}" y="0" width="4" height="${h}" fill="#2A3036"/>`;
  for (let r = 0; r < ROWS; r++) s += `<rect x="0" y="${(r + 1) * PY + 6}" width="${w}" height="5" fill="#FF5A1F"/><rect x="0" y="${(r + 1) * PY + 11}" width="${w}" height="1.5" fill="#A8320B"/>`;
  return { w, h, s };
}

/** @returns {{el: HTMLElement, update: (s: {net: Record<string,number>, receipts?: Record<string,number>, note?: string}) => void}} */
export function warehouse({ title, tag = "", compact = false }) {
  const frame = bayFrame();
  const bays = SKUS.map((k) => {
    const slots = [];
    let icons = "";
    for (let i = 0; i < CAP; i++) {
      const r = Math.floor(i / COLS), c = i % COLS;
      // fill order: bottom shelf first, left to right, so a nearly empty bay reads as nearly empty
      const row = ROWS - 1 - r;
      icons += `<svg class="wh-i" data-i="${i}" x="${9 + c * PX}" y="${row * PY + 15}" width="26" height="21" viewBox="0 0 20 16"><rect class="wh-halo" x="0.75" y="0.75" width="18.5" height="14.5" fill="none" stroke="#FF5A1F" stroke-width="1.5" stroke-dasharray="3 2"/>${ICONS[k.icon]}</svg>`;
      slots.push(i);
    }
    const svg = `<svg class="wh-shelf" viewBox="0 0 ${frame.w} ${frame.h}" role="presentation" aria-hidden="true" focusable="false" xmlns="${NS}">${frame.s}${icons}</svg>`;
    const qty = el("p", { class: "wh-qty t-num" });
    const sub = el("p", { class: "wh-sub" });
    const wait = el("p", { class: "wh-wait t-num" });
    const node = el("div", { class: "wh-bay", "data-sku": k.id },
      el("h4", { class: "wh-name" }, k.name),
      el("div", { class: "wh-shelf-wrap", html: svg }),
      qty, sub, wait);
    return { k, node, qty, sub, wait };
  });
  const head = el("div", { class: "wh-roof" }, el("p", { class: "wh-title" }, title), tag ? el("span", { class: "wh-tag" }, tag) : "");
  const key = el("p", { class: "wh-key" }, `One box icon = ${SKUS.map((k) => `${fmt.int(k.per)} ${k.name.toLowerCase()}`).join(", ")}.`);
  const root = el("figure", { class: `wh${compact ? " wh-compact" : ""}`, role: "group", "aria-label": title },
    head, el("div", { class: "wh-bays" }, bays.map((b) => b.node)), key);

  function update({ net, receipts = {}, note }) {
    for (const b of bays) {
      const n = net[b.k.id], phys = Math.max(n, 0), owed = Math.max(-n, 0), got = receipts[b.k.id] || 0;
      const icons = phys === 0 ? 0 : Math.min(CAP, Math.max(1, Math.round(phys / b.k.per)));
      const fresh = got > 0 && phys > 0 ? Math.min(icons, Math.max(1, Math.round(got / b.k.per))) : 0;
      b.node.querySelectorAll(".wh-i").forEach((svg) => {
        const i = +svg.dataset.i;
        svg.classList.toggle("is-on", i < icons);
        svg.classList.toggle("is-new", i < icons && i >= icons - fresh);
      });
      b.node.classList.toggle("is-empty", phys === 0);
      b.qty.textContent = `${fmt.int(Math.round(phys))} on shelf`;
      b.sub.textContent = got > 0 ? `+${fmt.int(got)} arrived` : "";
      b.wait.textContent = owed > 0 ? `${fmt.int(Math.round(owed))} orders waiting` : "";
      b.wait.hidden = owed === 0;
      b.sub.hidden = got === 0;
    }
    if (note !== undefined) root.dataset.note = note;
  }
  return { el: root, update };
}
