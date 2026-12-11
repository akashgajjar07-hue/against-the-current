// Local disclosures (<details class="research">) hold the technical depth. Deep links into them open them,
// and charts drawn while a disclosure was closed redraw when it opens. There is no global reading mode.
import { $$ } from "./util.js";

export function revealForHash() {
  const id = decodeURIComponent(location.hash.slice(1));
  const t = id && document.getElementById(id);
  if (!t) return;
  for (const d of $$("details")) if (d === t || d.contains(t)) d.open = true;
}

export function initDisclosures() {
  document.addEventListener("toggle", (e) => {
    if (e.target instanceof HTMLDetailsElement && e.target.open) document.dispatchEvent(new CustomEvent("atc:resize"));
  }, true);
  window.addEventListener("hashchange", revealForHash);
  revealForHash();
}
