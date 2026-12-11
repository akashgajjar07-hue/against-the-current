import { $, $$, inlinePatterns, el } from "./util.js";
import { initCh00 } from "./ch00.js";
import { initCh01 } from "./ch01.js";
import { initCh02 } from "./ch02.js";
import { initCh03 } from "./ch03.js";
import { initCh04 } from "./ch04.js";
import { initDisclosures, revealForHash } from "./reveal.js";
import { initEngine, initDayDemo } from "./engine.js";
import { initK5 } from "./k5.js";
import { initLab } from "./lab.js";
import { initBigChart } from "./bigchart.js";

// ---- chapter nav: aria-current follows the chapter in view; normal scrolling, never hijacked ----
function initNav() {
  const links = $$(".chapter-nav a");
  const set = (id) => links.forEach((a) => {
    if (a.dataset.ch === id) {
      a.setAttribute("aria-current", "page");
      // keep the active chip visible in the mobile strip without scrolling the page
      const ol = a.closest("ol");
      const l = a.offsetLeft - ol.offsetLeft, r = l + a.offsetWidth;
      if (l < ol.scrollLeft) ol.scrollLeft = l;
      else if (r > ol.scrollLeft + ol.clientWidth - 48) ol.scrollLeft = r - ol.clientWidth + 48;
    } else a.removeAttribute("aria-current");
  });
  const visible = new Map();
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) visible.set(e.target.id, e.intersectionRatio);
    let best = null, ratio = 0;
    for (const [id, r] of visible) if (r > ratio) { best = id; ratio = r; }
    if (best) set(best);
  }, { rootMargin: "-72px 0px -45% 0px", threshold: [0, 0.05, 0.2, 0.5] });
  $$("section.chapter").forEach((s) => io.observe(s));
  set((location.hash || "#00").slice(1).slice(0, 2));
}

async function revealHash() {
  const id = location.hash.slice(1);
  const t = id && document.getElementById(id);
  if (!t) return;
  // The browser's own (smooth) anchor scroll ran before the charts existed; override it without animation.
  const html = document.documentElement;
  // Lazy images above the target would shift it when they load: load them first (bounded wait).
  document.images.length && document.querySelectorAll("img[loading=lazy]").forEach((i) => { i.loading = "eager"; });
  await Promise.race([Promise.all([...document.images].map((i) => (i.complete ? null : i.decode().catch(() => null)))), new Promise((r) => setTimeout(r, 2500))]);
  html.style.scrollBehavior = "auto";
  const frame = () => new Promise((r) => requestAnimationFrame(() => r()));
  for (let i = 0; i < 4; i++) { t.scrollIntoView({ block: "start" }); await frame(); }
  html.style.scrollBehavior = "";
}

async function run(name, fn) {
  try { await fn(); }
  catch (err) {
    console.error(`[${name}]`, err);
    const sec = document.getElementById(name);
    if (sec) sec.append(el("p", { class: "no-data", role: "alert" }, `This chapter could not load its data (${err.message}).`));
  }
}

async function boot() {
  initDisclosures();
  initNav();
  await inlinePatterns().catch((e) => console.error("patterns", e));
  await Promise.all([
    run("00", initCh00), run("01", initCh01), run("02", initCh02), run("03", initCh03), run("04", initCh04),
    run("two-slots", initEngine), run("warehouse", initDayDemo), run("k5-journey", initK5), run("lab", initLab), run("bigchart", initBigChart),
  ]);
  $("#load-status").textContent = "All chapters loaded.";
  // Charts, fonts and images change heights; re-apply the deep link once layout is final.
  await Promise.race([
    Promise.all([document.fonts.ready, ...[...document.images].map((i) => (i.complete ? null : i.decode().catch(() => null)))]),
    new Promise((r) => setTimeout(r, 4000)),
  ]);
  revealForHash();
  await revealHash();
  document.documentElement.dataset.ready = "true";
}

let resizeT;
window.addEventListener("resize", () => {
  clearTimeout(resizeT);
  resizeT = setTimeout(() => document.dispatchEvent(new CustomEvent("atc:resize")), 200);
});

boot();
