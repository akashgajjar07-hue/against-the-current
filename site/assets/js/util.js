// Shared helpers. Every number shown on the page comes from site/data/** JSON; nothing here invents values.
export const d3 = window.d3;

const cache = new Map();
export async function load(path) {
  if (!cache.has(path)) {
    const get = (tries) => fetch(`data/${path}`).then((r) => {
      if (!r.ok) throw new Error(`${path}: HTTP ${r.status}`);
      return r.json();
    }, (err) => {
      // one retry for transient network failures (never for HTTP errors)
      if (tries > 0) return new Promise((res) => setTimeout(res, 300)).then(() => get(tries - 1));
      throw err;
    });
    cache.set(path, get(1));
  }
  return cache.get(path);
}

export const $ = (sel, root = document) => root.querySelector(sel);
export const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

export function el(tag, attrs = {}, ...kids) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k === "class") n.className = v;
    else if (k === "html") n.innerHTML = v;
    else if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
    else n.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat()) if (kid != null && kid !== false) n.append(kid instanceof Node ? kid : document.createTextNode(String(kid)));
  return n;
}

// ---- number formats (en-GB) ----
const nf0 = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 0 });
const nf1 = new Intl.NumberFormat("en-GB", { maximumFractionDigits: 1, minimumFractionDigits: 1 });
export const fmt = {
  int: (v) => (v == null || Number.isNaN(v) ? "—" : nf0.format(Math.round(v))),
  aed: (v) => (v == null ? "—" : `AED ${nf0.format(Math.round(v))}`),
  signed: (v) => (v == null ? "—" : `${v > 0 ? "+" : v < 0 ? "−" : ""}${nf0.format(Math.abs(Math.round(v)))}`),
  pct: (v, dp = 1) => (v == null ? "—" : `${(v * 100).toFixed(dp)}%`),
  pct0: (v) => (v == null ? "—" : `${Math.round(v * 100)}%`),
  one: (v) => (v == null ? "—" : nf1.format(v)),
  date: (s) => {
    if (!s) return "—";
    const d = new Date(`${s}T00:00:00Z`);
    return d.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });
  },
};

const PROV_WORD = { REAL: "Real", DERIVED: "Derived", ASSUMED: "Assumed", SIMULATED: "Simulated" };
export function prov(p, extra = "") {
  const key = String(p || "").toUpperCase();
  const s = el("span", { class: `prov prov-${key.toLowerCase()}` }, el("span", { class: "sr-only" }, "Provenance: "), PROV_WORD[key] || key);
  if (extra) s.append(` · ${extra}`);
  return s;
}

export function status(kind, word) {
  return el("span", { class: `status status-${kind}` }, word);
}

export function noData(container, msg = "No data") {
  container.replaceChildren(el("p", { class: "no-data" }, msg));
}

// Simple table builder. cols: [{key, label, num, render}]
export function table(tbl, cols, rows, caption) {
  tbl.replaceChildren();
  if (caption) tbl.append(el("caption", {}, caption));
  const thead = el("thead", {}, el("tr", {}, cols.map((c) => el("th", { scope: "col", class: c.num ? "num" : null }, c.label))));
  const tbody = el("tbody", {}, rows.map((r) => el("tr", {}, cols.map((c, i) => {
    const v = c.render ? c.render(r) : r[c.key];
    const cell = el(i === 0 && c.rowHeader !== false ? "th" : "td", { class: [c.num ? "num" : "", c.cls || ""].join(" ").trim() || null, scope: i === 0 && c.rowHeader !== false ? "row" : null });
    if (v instanceof Node) cell.append(v); else if (Array.isArray(v)) cell.append(...v); else cell.textContent = v ?? "—";
    return cell;
  }))));
  tbl.append(thead, tbody);
}

const csvStore = new Map();
export function registerCsv(name, header, rows) { csvStore.set(name, [header, ...rows]); }
document.addEventListener("click", (e) => {
  const a = e.target.closest("a.csv-link");
  if (!a) return;
  e.preventDefault();
  const rows = csvStore.get(a.dataset.csv);
  if (!rows) return;
  const text = rows.map((r) => r.map((v) => (/[",\n]/.test(String(v)) ? `"${String(v).replace(/"/g, '""')}"` : v)).join(",")).join("\n");
  const url = URL.createObjectURL(new Blob([text], { type: "text/csv" }));
  const link = el("a", { href: url, download: `against-the-current-${a.dataset.csv}.csv` });
  document.body.append(link); link.click(); link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});

export function bind(name, text) {
  for (const n of $$(`[data-bind="${name}"]`)) n.textContent = text;
}

export function svgSize(container, ratio, minH = 160) {
  const w = Math.max(280, container.clientWidth || 600);
  return { w, h: Math.max(minH, Math.round(w * ratio)) };
}

// ---- drawer (dialog with focus trap) ----
let lastTrigger = null;
export function openDrawer(title, bodyNodes, trigger) {
  const drawer = $("#drawer"), scrim = $("#drawer-scrim");
  lastTrigger = trigger || document.activeElement;
  $("#drawer-title").textContent = title;
  $("#drawer-body").replaceChildren(...bodyNodes);
  drawer.hidden = false; scrim.hidden = false;
  document.body.style.overflow = "hidden";
  $(".drawer-close", drawer).focus();
}
export function closeDrawer() {
  const drawer = $("#drawer");
  if (drawer.hidden) return;
  drawer.hidden = true; $("#drawer-scrim").hidden = true;
  document.body.style.overflow = "";
  if (lastTrigger) lastTrigger.focus();
}
function trapFocus(e) {
  const drawer = $("#drawer");
  if (drawer.hidden || e.key !== "Tab") return;
  const f = $$("button, a[href], [tabindex]:not([tabindex='-1'])", drawer).filter((n) => !n.hidden);
  if (!f.length) return;
  if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
  else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
}

// ---- popover ----
let popTrigger = null;
export function openPopover(trigger, nodes) {
  const pop = $("#popover");
  popTrigger = trigger;
  pop.replaceChildren(...nodes, el("button", { class: "btn btn-secondary btn-sm", type: "button", onclick: closePopover }, "Close"));
  pop.hidden = false;
  const r = trigger.getBoundingClientRect();
  const left = Math.min(window.scrollX + r.left, window.scrollX + document.documentElement.clientWidth - pop.offsetWidth - 16);
  pop.style.left = `${Math.max(16, left)}px`;
  pop.style.top = `${window.scrollY + r.bottom + 8}px`;
  pop.querySelector("button").focus();
}
export function closePopover() {
  const pop = $("#popover");
  if (pop.hidden) return;
  pop.hidden = true;
  if (popTrigger) popTrigger.focus();
}

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") { closeDrawer(); closePopover(); }
  trapFocus(e);
});
document.addEventListener("click", (e) => {
  if (e.target.closest(".drawer-close") || e.target.id === "drawer-scrim") closeDrawer();
  const pop = $("#popover");
  if (!pop.hidden && !pop.contains(e.target) && !e.target.closest(".evidence-link")) closePopover();
});

// Pressed-state toggle groups
export function toggleGroup(root, attr, onChange) {
  const btns = $$(`button[data-${attr}]`, root);
  btns.forEach((b) => b.addEventListener("click", () => {
    btns.forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    onChange(b.dataset[attr]);
  }));
  const cur = btns.find((b) => b.getAttribute("aria-pressed") === "true") || btns[0];
  return cur?.dataset[attr];
}

export function inlinePatterns() {
  return fetch("assets/img/patterns.svg").then((r) => r.text()).then((t) => { $("#patterns").innerHTML = t; });
}

// SKU display names come from cases.json (ASSUMED inputs), never typed here.
export async function skuNames() {
  const c = await load("model/cases.json");
  return Object.fromEntries(c.data.cases.B.skus.map((s) => [s.id, s.name]));
}
