// 00 The Breaking Point: event date, headline finding, KPI strip. All values read from site/data JSON.
import { load, $, el, fmt, prov, bind, openPopover } from "./util.js";
import { signalSeries, baselineSamePeriod } from "./signal.js";

export async function initCh00() {
  const [events, rb, fr, acc, choke, fresh] = await Promise.all([
    load("evidence/events.json"), load("model/results_base.json"), load("model/frontier.json"),
    load("model/acceptance.json"), load("signal/chokepoints_daily.json"), load("signal/freshness.json"),
  ]);

  // --- event date + evidence popover ---
  const evs = events.data.events;
  const closure = evs.find((e) => e.id === "hormuz-strikes-closure");
  if (closure) bind("hormuz-date", new Date(`${closure.date}T00:00:00Z`).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" }));
  document.addEventListener("click", (e) => {
    const a = e.target.closest(".evidence-link");
    if (!a) return;
    e.preventDefault();
    const ev = evs.find((x) => x.id === a.dataset.event);
    if (!ev) return;
    openPopover(a, [
      el("h4", { id: "popover-title" }, ev.title),
      el("p", {}, prov("REAL", ev.confidence), " ", fmt.date(ev.date)),
      el("p", {}, ev.summary),
      el("p", { class: "source-line" }, el("a", { href: ev.source_url, rel: "noopener" }, ev.source_name)),
    ]);
  });

  // --- headline finding (SIMULATED). The early "vs planner rule" gap is told only as a superseded step (ch03, ch04). ---
  const fA = fr.data.cases.A.models;
  const fB = fr.data.cases.B.models;
  const corrRel = [...fA.correlated.points, ...fB.correlated.points].map((p) => p.rel_advantage);
  const indepFlat = fA.independent.points.filter((p) => p.label === "no_material_difference").map((p) => p.q);
  const cells = [];
  for (const c of Object.values(acc.data.cases)) for (const pol of Object.values(c.primary)) for (const v of ["v1", "v2"]) cells.push(pol[v].passed);
  const nFail = cells.filter((x) => !x).length;
  $("#finding-text").replaceChildren(
    "No optimiser passed the test it registered before any result was seen: ", el("strong", {}, `${nFail} of ${cells.length}`), " acceptance cells failed. ",
    "Its edge over a planner's rule of thumb depended on how carriers refuse diversion requests. With vessel-level refusals it stayed ",
    el("strong", {}, `${fmt.pct0(Math.min(...corrRel))}–${fmt.pct0(Math.max(...corrRel))}`), " cheaper than the best rule. With independent refusals at ",
    el("strong", {}, `${fmt.pct0(Math.min(...indepFlat))}–${fmt.pct0(Math.max(...indepFlat))}`), " (Case A) the difference was not material.",
  );

  // --- KPI strip: Hormuz now vs baseline (REAL / DERIVED) + simulated headline ---
  const kpi = $("#kpi-00");
  if (choke.meta.status !== "OK") {
    kpi.replaceChildren(el("p", { class: "no-data" }, "No data · PortWatch snapshot not available"));
    return;
  }
  const h = signalSeries(choke, "chokepoint6", "n_total");
  const last = h.lastObserved();
  const base = baselineSamePeriod(h, last.date);
  const fH = fresh.data.series.find((s) => s.portid === "chokepoint6");
  kpi.replaceChildren(
    el("div", { class: "kpi" },
      el("span", { class: "t-kpi" }, fmt.one(last.ma7)),
      el("span", { class: "kpi-clause" }, "ships a day through Hormuz, seven-day mean"),
      prov("DERIVED"),
      el("span", { class: "source-line" }, `${choke.meta.attribution} · to ${fmt.date(last.date)} · lag ${fH?.lag_days ?? "—"} days`)),
    el("div", { class: "kpi" },
      el("span", { class: "t-kpi" }, base ? fmt.pct0(last.ma7 / base.mean) : "—"),
      el("span", { class: "kpi-clause" }, `of the 2019–2022 average for the same weeks (${base ? fmt.one(base.mean) : "—"} a day)`),
      prov("DERIVED"),
      el("span", { class: "source-line" }, `Same day-of-year window, ${base?.years ?? "—"} baseline years · AIS-based: misses "dark" transits, so read direction, not volume · ${choke.meta.transformation}`)),
    el("div", { class: "kpi" },
      el("span", { class: "t-kpi" }, `${nFail}/${cells.length}`),
      el("span", { class: "kpi-clause" }, "pre-registered acceptance cells failed"),
      prov("SIMULATED"),
      el("span", { class: "source-line" }, "acceptance.json · fictional importer")),
  );
}
