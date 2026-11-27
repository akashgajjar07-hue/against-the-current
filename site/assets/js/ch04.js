// 04 Evidence Room: method parameters, protocol hash, corrections, assumptions register, timeline, sources, AI status.
import { load, $, el, fmt, prov, table, bind, skuNames } from "./util.js";

export async function initCh04() {
  const [fr, rb, acc, cases, events, sources, ai, names] = await Promise.all([
    load("model/frontier.json"), load("model/results_base.json"), load("model/acceptance.json"), load("model/cases.json"),
    load("evidence/events.json"), load("evidence/sources.json"), load("ai/evaluation.json"), skuNames(),
  ]);
  const F = fr.data;
  bind("S", fmt.int(F.optimisation.S));
  bind("opt-seed", String(F.optimisation.seed));
  bind("N", fmt.int(F.evaluation.N));
  bind("eval-seed", String(F.evaluation.seed));
  bind("materiality", fmt.pct0(F.materiality));
  bind("sha", fr.meta.protocol_sha256);

  // corrections: numbers from JSON
  const A = rb.data.cases.A.policies;
  bind("adv-p2", `${fmt.pct(-A.P5.paired.P2.diff_mean / A.P2.mean)} vs the planner rule (superseded)`);
  bind("adv-p2plus", `${fmt.pct(acc.data.cases.A.primary.P5.v2.i.rel_adv)} vs a stronger rule`);
  let n = 0, f = 0;
  for (const c of Object.values(acc.data.cases)) for (const p of Object.values(c.primary)) for (const v of ["v1", "v2"]) { n++; if (!p[v].passed) f++; }
  bind("acc-fail", `${f} of ${n}`);

  // assumptions register (Case B, ASSUMED)
  const B = cases.data.cases.B;
  const rows = [
    ...B.skus.map((s) => ({ name: `${s.name}`, value: `demand ${fmt.int(s.weekly_demand)}/wk · on hand ${fmt.int(s.on_hand)} · value AED ${fmt.int(s.unit_value)} · shortage penalty AED ${fmt.int(s.penalty)}/unit-wk · ${s.air_able && s.air_kg_per_unit != null ? `${s.air_kg_per_unit} kg/unit by air` : "not air-freightable"}`, p: s.provenance })),
    { name: "Air freight", value: `AED ${B.air.rate_aed_per_kg}/kg · allotment ${fmt.int(B.air.allotment_kg)} kg`, p: "ASSUMED" },
    { name: "Truck slots", value: `${B.truck_slots} confirmed · ${B.truck_slots_forced} taken by a carrier-imposed discharge · ${B.truck_slots_left_for_decisions} left`, p: "ASSUMED" },
    { name: "Demand variability", value: `coefficient of variation ${B.demand_cv}`, p: "ASSUMED" },
    { name: "Option costs per box", value: Object.entries(B.containers.find((c) => c.decidable).option_costs).map(([k, v]) => `${k} AED ${fmt.int(v)}`).join(" · "), p: "ASSUMED" },
    ...Object.entries(B.distributions).map(([k, d]) => ({ name: `Arrival week, ${k}`, value: d.map((x) => `wk ${x.week}${x.week > B.horizon_weeks ? "+" : ""}: ${fmt.pct0(x.p)}`).join(" · "), p: "ASSUMED" })),
    { name: "Planning horizon", value: `${B.horizon_weeks} weeks`, p: "ASSUMED" },
  ];
  table($("#assumptions"), [
    { label: "Input", render: (r) => r.name },
    { label: "Value", render: (r) => r.value },
    { label: "Provenance", rowHeader: false, render: (r) => prov(r.p) },
  ], rows, `Meridian Gulf Trading LLC is fictional · source: site/data/model/cases.json (engine/atc/config.py)`);

  // timeline
  const evs = [...events.data.events].sort((a, b) => (a.date < b.date ? 1 : -1));
  table($("#timeline"), [
    { label: "Date", cls: "id", render: (e) => e.date },
    { label: "Event", render: (e) => [el("strong", {}, e.title), el("br"), e.summary] },
    { label: "Confidence", render: (e) => e.confidence },
    { label: "Source", rowHeader: false, render: (e) => el("a", { href: e.source_url, rel: "noopener" }, e.source_name) },
  ], evs, `${events.data.counts.total} dated events · ${events.data.counts.verified} verified, ${events.data.counts.secondary} secondary, ${events.data.counts.unverified} unverified`);

  // datasets + sources
  table($("#datasets"), [
    { label: "Dataset", render: (d) => el("a", { href: d.url, rel: "noopener" }, d.name) },
    { label: "Attribution and terms", render: (d) => [
      d.attribution ? el("strong", {}, d.attribution) : "", d.attribution ? el("br") : "",
      d.transformation ? el("span", {}, d.transformation) : "", d.transformation ? el("br") : "",
      d.terms_url ? el("span", {}, "Terms: ", el("a", { href: d.terms_url, rel: "noopener" }, "IMF Copyright and Usage, Special Terms for Statistical Data"), ", reviewed 27 Nov 2026. Non-commercial use; commercial reuse would require permission from copyright@imf.org.") : d.terms,
    ] },
  ], sources.data.datasets, "Datasets");
  table($("#sources"), [
    { label: "Source", render: (s) => el("a", { href: s.url, rel: "noopener" }, s.name) },
    { label: "Published", render: (s) => (s.published || []).join(", ") || "—" },
    { label: "Confidence", render: (s) => s.confidence },
    { label: "Events", rowHeader: false, render: (s) => String((s.events || []).length) },
  ], sources.data.sources, `Source register (${sources.data.count})`);

  // AI evaluation status
  const box = $("#ai-eval");
  if (ai.meta.status === "OK" && ai.data) {
    const d = ai.data;
    box.replaceChildren(el("p", {}, prov("SIMULATED", "evaluated")), el("p", {}, d.summary || "Evaluation results available."),
      el("p", { class: "source-line" }, `site/data/ai/evaluation.json · ${ai.meta.generated_at}`));
  } else {
    box.replaceChildren(el("p", { class: "no-data ai-status" }, "Not yet run"),
      el("p", { class: "t-small" }, "A small, offline test of template versus grounded-LLM explanations is designed but has not been run. Nothing on this page is generated by an LLM at view time, and no API key is used."));
  }
  void names;
}
