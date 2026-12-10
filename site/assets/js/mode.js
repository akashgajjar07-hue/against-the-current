// Simple / Expert reading depth. Without JavaScript everything stays visible (progressive enhancement).
// Simple hides .expert-only blocks; Expert shows everything. Essential limitations are never expert-only.
import { $, $$ } from "./util.js";

const KEY = "atc-mode";
const get = () => { try { return localStorage.getItem(KEY); } catch { return null; } };
const put = (v) => { try { localStorage.setItem(KEY, v); } catch { /* private mode: fine */ } };

export function setMode(m, persist = true) {
  document.documentElement.dataset.mode = m;
  $$(".mode-btn").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.mode === m)));
  if (persist) put(m);
  document.dispatchEvent(new CustomEvent("atc:resize"));
}

// If a deep link lands inside Expert-only content, switch to Expert so the target is visible.
export function revealForHash() {
  const id = decodeURIComponent(location.hash.slice(1));
  const t = id && document.getElementById(id);
  if (t && t.closest(".expert-only") && document.documentElement.dataset.mode !== "expert") setMode("expert", false);
  if (t) for (const d of $$("details", document)) if (d.contains(t)) d.open = true;
}

export function initMode() {
  const saved = get();
  setMode(new URLSearchParams(location.search).get("mode") === "expert" ? "expert" : saved === "expert" ? "expert" : "simple", false);
  $$(".mode-btn").forEach((b) => b.addEventListener("click", () => setMode(b.dataset.mode)));
  window.addEventListener("hashchange", revealForHash);
  revealForHash();
}
