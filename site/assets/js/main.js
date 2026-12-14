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
  // Active chip = the zone under a line a third of the way down the viewport. "Try it" is a zone inside chapter 00.
  const header = $("header.masthead");
  const chapters = $$("section.chapter");
  let current = null, frame = 0;
  const tick = () => {
    const probe = header.offsetHeight + (window.innerHeight - header.offsetHeight) / 3;
    const exercise = document.getElementById("two-slots").getBoundingClientRect();
    let id = chapters[0].id;
    for (const s of chapters) if (s.getBoundingClientRect().top <= probe) id = s.id;
    if (exercise.top <= probe && exercise.bottom > probe) id = "two-slots";
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2) id = chapters.at(-1).id;
    if (id !== current) set((current = id));
  };
  const queue = () => { frame ||= requestAnimationFrame(() => { frame = 0; tick(); }); };
  window.addEventListener("scroll", queue, { passive: true });
  window.addEventListener("resize", queue);
  document.addEventListener("atc:resize", queue);
  new ResizeObserver(() => { document.documentElement.style.setProperty("--scroll-offset", `${header.offsetHeight}px`); queue(); }).observe(header);
  new ResizeObserver(queue).observe(document.body);
  tick();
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
