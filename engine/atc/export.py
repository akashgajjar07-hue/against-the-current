"""Write site/data/model/*.json (CONTRACTS s.3-4). Every file: {"meta": {...}, "data": {...}}.

Costs in AED rounded to whole AED; rates 0-1 with 4 dp. All model outputs SIMULATED, inputs ASSUMED.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from .config import ELIGIBILITY_STATES, OPTION_LABELS, T, get_case
from .eligibility import gate_table
from .metrics import public_paired, public_summary, rnd_cost, rnd_rate
from .policies import POLICY_META

GENERATOR = "engine/atc/export.py"
FICTION_NOTE = ("Fictional importer Meridian Gulf Trading LLC (KEZAD, Abu Dhabi). All inputs ASSUMED; all outputs "
                "SIMULATED. Not evidence of achievable savings.")
POLICY_ORDER = ["P0", "P2", "P2+", "P3", "P4", "P5", "P6", "P5r(0.3,independent)", "P6r(0.3,independent)",
                "P5r(0.3,correlated)"]
MODEL_FILES = ["cases", "policies", "results_base", "frontier", "acceptance", "economics", "domino", "convergence",
               "stress", "sensitivity"]


def _meta(fid, provenance, sha, source, notes, generated_at):
    return dict(id=fid, provenance=provenance, generated_at=generated_at, generator=GENERATOR, source=source,
                notes=[FICTION_NOTE] + list(notes), protocol_sha256=sha)


def _write(out_dir: Path, fid: str, meta: dict, data):
    out_dir.mkdir(parents=True, exist_ok=True)
    p = out_dir / f"{fid}.json"
    p.write_text(json.dumps(dict(meta=meta, data=data), indent=1, ensure_ascii=False, allow_nan=False))
    size = p.stat().st_size
    assert size < 500_000, f"{p} is {size} bytes (> 500 KB)"
    return p


def _pol_family(pid):
    base = pid.split("(")[0]
    return POLICY_META[base]


def _pol_public(case, pid, rec):
    meta = _pol_family(pid)
    label = meta["label"] + (f" ({pid.split('(')[1].rstrip(')').replace(',', ', ')})" if "(" in pid else "")
    return dict(id=pid, label=label, family=meta["family"], description=meta["description"],
                decided_under=rec["decided_under"], route=rec["route"], air={k: int(v) for k, v in rec["air"].items()},
                diverted=[c for c in rec["diverted"].split(",") if c and c != "none"],
                solve_seconds=(rec.get("solve") or {}).get("seconds"))


def _dist_list(d):
    return [dict(week=int(k), p=rnd_rate(v)) for k, v in d.items()]


# ------------------------------------------------------------------ files
def cases_json(R):
    out = {}
    for cid in ["A", "B"]:
        c = get_case(cid)
        gt = gate_table(c)
        out[cid] = dict(
            id=cid, label=c.label, notes=c.notes, horizon_weeks=T, truck_slots=c.kf_cap,
            truck_slots_forced=c.forced_kf_slots(), truck_slots_left_for_decisions=c.kf_slots_for_decisions(),
            air=dict(rate_aed_per_kg=c.air_rate, allotment_kg=c.air_cap_kg), demand_cv=c.demand_cv,
            distributions={lane: _dist_list(d) for lane, d in c.lanes.items()}, plan_weeks=c.plan_weeks,
            skus=[dict(id=s, name=v["name"], weekly_demand=v["d"], on_hand=v["oh"], unit_value=v["v"], penalty=v["p"],
                       holding=round(v["h"], 4), air_kg_per_unit=v["kg"], air_able=bool(v["kg"]), provenance="ASSUMED")
                  for s, v in c.skus.items()],
            containers=[dict(id=k, carrier=v["carrier"], vessel=v["vessel"], refusal_group=v["group"],
                             eligibility_state=v["state"], state_label=gt[k]["state_label"], contents=v["contents"],
                             options_allowed=gt[k]["options"], decidable=gt[k]["decidable"],
                             refusal_applies=gt[k]["refusal_applies"], option_costs=v["cost"], arrival_lane=v["lanes"],
                             provenance="ASSUMED")
                        for k, v in c.containers.items()],
        )
    data = dict(cases=out, eligibility_states=ELIGIBILITY_STATES, options=OPTION_LABELS,
                refusal_rule="COD (KF) request for E1/E2 accepted iff U < 1-q; refused -> WAIT arrival and WAIT cost",
                currency="AED")
    return data


def policies_json(R):
    out = {}
    for cid, C in R["cases"].items():
        c = get_case(cid)
        out[cid] = [_pol_public(c, pid, C["policies"][pid]) for pid in POLICY_ORDER if pid in C["policies"]]
    return dict(cases=out, policy_order=POLICY_ORDER)


def results_base_json(R):
    out = {}
    for cid, C in R["cases"].items():
        pols = {}
        for pid in POLICY_ORDER:
            m = C["base"][pid]
            d = C["det"][pid]
            pols[pid] = dict(**public_summary(m),
                             paired={ref: public_paired(p) for ref, p in m["paired"].items()},
                             deterministic=dict(total=rnd_cost(d["total"]), short_unit_weeks=round(d["short_uw"], 1),
                                                fill=rnd_rate(d["fill"]), spend=rnd_cost(d["spend"]),
                                                trajectory={s: [round(x, 1) for x in v] for s, v in d["trajectory"].items()}))
        out[cid] = dict(policies=pols, order=POLICY_ORDER)
    return dict(scenario_set=dict(delays="correlated", refusal_q=0.0, N=R["settings"]["N"], seed=R["settings"]["ev_seed"]),
                trajectory_note="End-of-week net inventory per SKU on planning dates with average demand (negative = backlog), weeks 1-8.",
                cases=out)


def frontier_json(R):
    out = {}
    for cid, C in R["cases"].items():
        models = {}
        for model, F in C["frontier"].items():
            pts = []
            for p in F["points"]:
                pts.append(dict(
                    q=p["q"], best_heuristic=p["best_heuristic"], label=p["label"],
                    rel_advantage=rnd_rate(p["rel_advantage"]),
                    P5r=dict(route=p["P5r"]["route"], air={k: int(v) for k, v in p["P5r"]["air"].items()},
                             diverted=p["P5r"]["diverted"]),
                    P6r=(dict(route=p["P6r"]["route"], air={k: int(v) for k, v in p["P6r"]["air"].items()},
                              diverted=p["P6r"]["diverted"]) if p["P6r"] else None),
                    eval={k: dict(mean=rnd_cost(v["mean"]), cvar95=rnd_cost(v["cvar95"]), fill=rnd_rate(v["fill"]),
                                  fill_by_sku={s: rnd_rate(f) for s, f in v["fill_by_sku"].items()})
                          for k, v in p["eval"].items()},
                    paired_P5r_vs_best=public_paired(p["paired_P5r_vs_best"]),
                    paired_P6r_vs_best=public_paired(p["paired_P6r_vs_best"]) if p["paired_P6r_vs_best"] else None,
                    paired_P5_vs_best=public_paired(p["paired_P5_vs_best"]),
                    paired_P5r_vs_P2=public_paired(p["paired_P5r_vs_P2"])))
            models[model] = dict(points=pts, labels=F["labels"], q_star_grid=F["q_star_grid"],
                                 q_star_interp=None if F["q_star_interp"] is None else round(F["q_star_interp"], 4))
        out[cid] = dict(models=models)
    return dict(q_grid=R["settings"]["q_grid"], materiality=R["settings"]["materiality"], primary_case="B",
                evaluation=dict(N=R["settings"]["N"], seed=R["settings"]["ev_seed"], delays="correlated"),
                optimisation=dict(S=R["settings"]["S"], seed=R["settings"]["opt_seed"]),
                labels_definition={
                    "optimiser_material": "P5r(q) beats best heuristic: 95% CI excludes 0 and advantage >= 2% of heuristic mean",
                    "heuristic_better": "best heuristic beats P5r(q): 95% CI excludes 0",
                    "no_material_difference": "otherwise"},
                best_heuristic_definition="lower mean of P2 and P2+ at that (model, q)",
                cases=out)


def _round_acc(x):
    if isinstance(x, dict):
        return {k: _round_acc(v) for k, v in x.items()}
    if isinstance(x, bool) or x is None or isinstance(x, (str, int)):
        return x
    if isinstance(x, float):
        return round(x, 4) if abs(x) < 10 else int(round(x))
    if isinstance(x, list):
        return [_round_acc(v) for v in x]
    return x


def acceptance_json(R):
    out = {}
    for cid, C in R["cases"].items():
        out[cid] = dict(primary={pid: _round_acc(v) for pid, v in C["acceptance"].items()},
                        secondary_refusal_base={pid: _round_acc(v) for pid, v in C["acceptance_secondary_refusal_base"].items()})
        if "acceptance_secondary_v1_original_S4" in C:
            out[cid]["secondary_v1_original_S4"] = {pid: _round_acc(v) for pid, v in C["acceptance_secondary_v1_original_S4"].items()}
    return dict(
        criteria=dict(
            v1="(i) beats P2 on paired mean, 95% CI excludes 0; (ii) CVaR95 <= 1.05 x P2; (iii) no SKU fill > 5 pts "
               "below P2; (iv) (i)&(ii) hold in >= 3 of 4 stresses",
            v2="H = better-by-mean of P2 and P2+ per scenario set; (i) beats H, CI excludes 0 AND advantage >= 2% of H "
               "mean; (ii) CVaR95 <= 1.05 x H; (iii) every SKU fill >= 0.70 and overall fill >= H - 0.02; (iv) (i)&(ii) "
               "in >= 3 of S1-S4"),
        stresses={"S1": "Khor Fakkan congestion", "S2": "Longer closure", "S3": "Demand CV 0.5",
                  "S4": "Correlated refusal q=0.3"},
        base_set="correlated delays, q=0, N=10000, seed 2026",
        secondary_notes=["secondary_refusal_base: base = independent refusal q=0.3; S1-S3 layered on it; S4 unchanged (pre-declared, exploratory)",
                         "secondary_v1_original_S4 (Case A only): published v1 with original S4 = independent refusal 30%"],
        cases=out)


def economics_json(R):
    out = {}
    for cid, C in R["cases"].items():
        c = get_case(cid)
        opts = {}
        for oid, E in C["economics"].items():
            exps = {}
            for eid, lst in E["experiments"].items():
                rows = []
                for x in lst:
                    rows.append(dict(
                        treatment=x["treatment"], policy=dict(route=x["policy"]["route"], air=x["policy"]["air"],
                                                              diverted=x["policy"]["diverted"]),
                        air_units_total=x["air_units_total"], diversion_changed=x["diversion_changed"],
                        metrics={k: dict(**{kk: vv for kk, vv in public_summary(v).items() if kk in
                                            ("mean", "cvar95", "fill", "fill_by_sku", "spend", "acquisition", "short_unit_weeks")},
                                         paired={r: public_paired(p) for r, p in v["paired"].items()})
                                 for k, v in x["rows"].items()}))
                exps[eid] = rows
            opts[oid] = dict(world=E["world"], untreated=dict(route=E["untreated"]["route"], air=E["untreated"]["air"],
                                                              diverted=E["untreated"]["diverted"]), experiments=exps)
        out[cid] = dict(optimisers=opts)
    return dict(
        definitions={
            "E-A": "acquisition only: each air unit charged its unit value v (phi=0)",
            "E-B": "terminal backlog only: backlog at week 8 charged 2 extra weeks of penalty",
            "E-C": "PO-replacement fraction phi: air unit charged (1-phi) v",
            "E-D": "residual value r (phi=0): surplus at week 8 beyond one week of demand credited r v, capped at air units",
            "E-E": "combined phi x r with terminal backlog; credit rate r (1-phi) v"},
        metrics_keys="metrics.{P2, P2+, untreated, treated}; untreated = optimiser decided without the treatment; all evaluated WITH the treatment",
        cases=out)


def convergence_json(R):
    return dict(cases={cid: [dict(S=x["S"], seed=x["seed"], diverted=x["diverted"], air=x["air"],
                                  oos_mean=rnd_cost(x["oos_mean"])) for x in C["convergence"]]
                       for cid, C in R["cases"].items()},
                evaluation="out-of-sample on base set (N=10000, seed 2026)")


def stress_json(R):
    out = {}
    for cid, C in R["cases"].items():
        out[cid] = {sid: {pid: dict(mean=rnd_cost(m["mean"]), cvar95=rnd_cost(m["cvar95"]), fill=rnd_rate(m["fill"]),
                                    fill_by_sku={s: rnd_rate(f) for s, f in m["fill_by_sku"].items()},
                                    paired={r: public_paired(p) for r, p in m["paired"].items()})
                          for pid, m in rows.items()} for sid, rows in C["stress"].items()}
    return dict(scenarios={"S1": "Khor Fakkan congestion: KF arrival {3:.2,4:.4,5:.3,6:.1}",
                           "S2": "Longer closure: WAIT arrival {6:.2,7:.3,8:.3,9:.2}",
                           "S3": "Demand CV 0.5", "S4": "Correlated (vessel-group) refusal q=0.3"},
                policies_fixed_as_decided=True, cases=out)


def sensitivity_json(R):
    out = {}
    for cid, C in R["cases"].items():
        out[cid] = {k: dict(multiplier=v["multiplier"],
                            P5=dict(route=v["P5"]["route"], air=v["P5"]["air"], diverted=v["P5"]["diverted"]),
                            P2plus=dict(route=v["P2plus"]["route"], air=v["P2plus"]["air"], diverted=v["P2plus"]["diverted"]),
                            rows={pid: dict(mean=rnd_cost(m["mean"]), cvar95=rnd_cost(m["cvar95"]), fill=rnd_rate(m["fill"]),
                                            paired={r: public_paired(p) for r, p in m["paired"].items()})
                                  for pid, m in v["rows"].items()})
                    for k, v in C["sensitivity"].items()}
    return dict(note="All SKU shortage penalties scaled; P5 and P2+ re-decided; P2 unchanged; evaluated with the same scaled penalties.",
                cases=out)


def domino_json(R):
    C = R["cases"]["B"]
    c = get_case("B")
    rec_id = "P5r(0.3,independent)"
    rec = C["policies"][rec_id]
    p2 = C["policies"]["P2"]
    ev = C["domino_eval"]
    dx = C["domino_extras"]
    det_r, det_2 = C["det"][rec_id], C["det"]["P2"]

    def tts(traj):
        return {s: next((t + 1 for t, x in enumerate(v) if x < 0), None) for s, v in traj.items()}

    tts_r, tts_2 = tts(det_r["trajectory"]), tts(det_2["trajectory"])
    lane = c.lanes
    ew = sum(k * v for k, v in lane["WAIT"].items())
    ek = sum(k * v for k, v in lane["KF"].items())
    pr = ev[rec_id]["paired"]["P2"]
    cover = {s: v["oh"] / v["d"] for s, v in c.skus.items()}
    A = "ASSUMED"
    S_ = "SIMULATED"
    cfg = "engine/atc/config.py (ASSUMED)"
    stages = [
        dict(n=1, title="Chokepoint disruption", provenance="REAL", value=None, unit="transits per day (7-day mean)",
             fill_from=dict(source="signal", file="signal/chokepoints_daily.json", portid="chokepoint6",
                            path="series[].ma7.n_total", dates_path="dates[]",
                            alert=dict(file="signal/detection.json", portid="chokepoint6", path="alerts[].five_dates"),
                            freshness=dict(file="signal/freshness.json"),
                            status_path="meta.status", render_no_data_unless="OK", null_means="no observation"),
             formula_text="robust z = 0.6745 (x - median) / MAD against a fixed 2019-2022 seasonal baseline",
             inputs=[],
             explanation="Observed transit counts (IMF PortWatch), 7-day mean. Filled by the site from the signal "
                         "snapshot; data recency is read from freshness.json. If meta.status is not OK the site shows "
                         "NO DATA."),
        dict(n=2, title="Carrier response", provenance="REAL", value=None, unit="dated advisories",
             fill_from=dict(source="signal", file="signal/detection.json", portid="chokepoint6",
                            path="alerts[].five_dates",
                            secondary=dict(file="evidence/events.json",
                                           filter={"title_or_summary_contains": ["carrier", "discharge", "Khor Fakkan", "Fujairah"]}),
                            status_path="meta.status", render_no_data_unless="OK"),
             formula_text="five dates per alert {event, observation, availability, detection, decision}; detection "
                          "against a fixed 2019-2022 seasonal baseline; carrier events are dated, sourced records",
             inputs=[],
             explanation="Carrier-imposed discharge changes and surcharges, from the evidence register. Filled by the site."),
        dict(n=3, title="East-coast port pressure", provenance=A, value=round(ek, 2), unit="expected arrival week via Khor Fakkan",
             formula_text="E[week_KF] = sum_w w * P(KF arrival = w)",
             inputs=[dict(name="KF arrival distribution", value=lane["KF"], provenance=A, source=cfg),
                     dict(name="Khor Fakkan port calls (context)", value=None, provenance="REAL", source="signal/ports_daily.json portid=port561 path=series[].ma7.portcalls")],
             explanation="The model does not observe congestion; it assumes a Khor Fakkan + truck arrival distribution. "
                         "Real port-call context can be shown beside it but does not feed the model."),
        dict(n=4, title="Importer option set", provenance=A, value=c.containers["K1"]["cost"]["KF"] - c.containers["K1"]["cost"]["WAIT"],
             unit="AED extra per change-of-destination request",
             formula_text="KF cost (COD 1,800 + truck 2,800 + handling 1,200) - WAIT cost (storage 3,856 + drayage 600)",
             inputs=[dict(name="WAIT cost per container", value=c.containers["K1"]["cost"]["WAIT"], provenance=A, source=cfg),
                     dict(name="KF cost per container", value=c.containers["K1"]["cost"]["KF"], provenance=A, source=cfg),
                     dict(name="COD refusal probability q (scenario)", value=0.3, provenance=A, source="protocol/experiment_protocol_v2.yaml"),
                     dict(name="decidable containers (E1/E2)", value=[k for k in c.containers if c.decidable(k)], provenance=A, source=cfg),
                     dict(name="gate-forced: K6 (E4) WAIT, K7 (E3) KF haul", value=c.forced(), provenance=A, source=cfg)],
             explanation="Only E1/E2 boxes are real decisions; a change-of-destination request can be refused, in which "
                         "case the box stays on contracted routing and pays the wait cost."),
        dict(n=5, title="Inland capacity", provenance=A, value=c.kf_slots_for_decisions(), unit="truck slots left for decisions",
             formula_text="confirmed slots (3) - slots taken by carrier-imposed K7 (1)",
             inputs=[dict(name="confirmed truck slots (this importer)", value=c.kf_cap, provenance=A, source=cfg),
                     dict(name="slots forced by E3 container K7", value=c.forced_kf_slots(), provenance=A, source=cfg),
                     dict(name="value of one extra slot (in-sample objective change, exploratory)", value=rnd_cost(dx["shadow_value"]),
                          provenance=S_, source="re-solve of P5r(0.3) with 4 slots, S=300 seed 7")],
             explanation="The carrier-imposed box consumes a slot before any decision is made, leaving two for the five "
                         "decidable boxes."),
        dict(n=6, title="Customs and bonded transit", provenance=A, value=1200, unit="AED handling/customs/docs per KF box",
             formula_text="included in KF cost; no separate customs delay modelled",
             inputs=[dict(name="handling/customs/docs", value=1200, provenance=A, source=cfg)],
             explanation="Bonded transit is represented as a cost inside the Khor Fakkan option; customs time is folded "
                         "into the arrival distribution."),
        dict(n=7, title="Arrival uncertainty", provenance=A, value=round(ew - ek, 2), unit="expected weeks gained by KF vs WAIT",
             formula_text="E[week_WAIT] - E[week_KF]",
             inputs=[dict(name="WAIT arrival distribution (9 = beyond horizon)", value=lane["WAIT"], provenance=A, source=cfg),
                     dict(name="KF arrival distribution", value=lane["KF"], provenance=A, source=cfg),
                     dict(name="air arrival distribution", value=lane["AIR"], provenance=A, source=cfg),
                     dict(name="K6 in-Gulf arrival distribution", value=lane["INGULF"], provenance=A, source=cfg)],
             explanation=f"Expected arrival week {round(ew, 2)} on contracted routing vs {round(ek, 2)} via Khor Fakkan."),
        dict(n=8, title="DC inventory", provenance=S_, value=rnd_rate(ev[rec_id]["p_any_short"]["A_drill"]),
             unit="probability drill kits go short in at least one week (recommended plan, MC)",
             formula_text="share of 10,000 scenarios with backlog > 0 in any week; plan-date first short week = first t "
                          "with I_t = I_{t-1} + arrivals_t - demand_t < 0 (null = never short on plan dates)",
             inputs=[dict(name="on-hand cover (weeks)", value={s: round(v, 2) for s, v in cover.items()}, provenance="DERIVED", source=cfg),
                     dict(name="first short week, recommended plan", value=tts_r, provenance=S_, source="det trajectory"),
                     dict(name="first short week, P2 rule", value=tts_2, provenance=S_, source="det trajectory"),
                     dict(name="trajectory, recommended plan", value=det_r["trajectory"], provenance=S_, source="det trajectory"),
                     dict(name="trajectory, P2 rule", value=det_2["trajectory"], provenance=S_, source="det trajectory"),
                     dict(name="P(any drill shortage), recommended (MC)", value=rnd_rate(ev[rec_id]["p_any_short"]["A_drill"]), provenance=S_, source="10,000 scenarios, q=0.3 independent"),
                     dict(name="P(any drill shortage), P2 (MC)", value=rnd_rate(ev["P2"]["p_any_short"]["A_drill"]), provenance=S_, source="10,000 scenarios, q=0.3 independent")],
             explanation="Deterministic plan trajectory (null = never short in the plan); Monte Carlo shortage "
                         "probabilities alongside."),
        dict(n=9, title="Customer fulfilment", provenance=S_, value=rnd_rate(ev[rec_id]["fill"]), unit="overall fill rate (MC mean)",
             formula_text="sum served / sum demand over 8 weeks, averaged over 10,000 scenarios",
             inputs=[dict(name="fill by SKU, recommended", value={s: rnd_rate(v) for s, v in ev[rec_id]["fill_by_sku"].items()}, provenance=S_, source="MC"),
                     dict(name="fill overall, P2", value=rnd_rate(ev["P2"]["fill"]), provenance=S_, source="MC"),
                     dict(name="fill by SKU, P2", value={s: rnd_rate(v) for s, v in ev["P2"]["fill_by_sku"].items()}, provenance=S_, source="MC")],
             explanation="Backlog model: unmet demand carries forward and is charged a penalty each week."),
        dict(n=10, title="Recommended response and trade-offs", provenance=S_, value=rnd_cost(pr["diff_mean"]),
             unit="AED paired mean difference vs P2 (negative = cheaper)",
             formula_text="mean_i [C_i(P5r) - C_i(P2)] +/- 1.96 sd/sqrt(N), same 10,000 scenarios",
             inputs=[dict(name="95% CI half-width", value=rnd_cost(pr["ci95_half"]), provenance=S_, source="MC"),
                     dict(name="P(recommended cheaper than P2)", value=rnd_rate(pr["p_better"]), provenance=S_, source="MC"),
                     dict(name="mean cost, recommended", value=rnd_cost(ev[rec_id]["mean"]), provenance=S_, source="MC"),
                     dict(name="mean cost, P2", value=rnd_cost(ev["P2"]["mean"]), provenance=S_, source="MC"),
                     dict(name="CVaR95, recommended", value=rnd_cost(ev[rec_id]["cvar95"]), provenance=S_, source="MC"),
                     dict(name="CVaR95, P2", value=rnd_cost(ev["P2"]["cvar95"]), provenance=S_, source="MC"),
                     dict(name="recommended plan", value=dict(route=rec["route"], air=rec["air"]), provenance=S_, source="P5r(0.3, independent), S=300 seed 7"),
                     dict(name="P2 plan", value=dict(route=p2["route"], air=p2["air"]), provenance=S_, source="P2 rule")],
             explanation="Paired comparison in a world where each change-of-destination request is refused with "
                         "probability 0.3 (ASSUMED). See acceptance.json for whether this clears the pre-registered bar."),
    ]
    return dict(case="B", recommended=dict(id=rec_id, route=rec["route"], air=rec["air"], diverted=rec["diverted"]),
                comparator=dict(id="P2", route=p2["route"], air=p2["air"], diverted=p2["diverted"]),
                evaluation_world="independent refusal q=0.3, correlated delays, N=10000, seed 2026",
                simulated_from_stage=8, stages=stages)


def write_all(R, out_dir) -> list:
    out_dir = Path(out_dir)
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    sha = R["protocol_sha256"]
    src = "engine/atc (python -m atc.experiments.run_all); protocol/experiment_protocol_v2.yaml"
    fast_note = ["FAST/CI RUN - not results"] if R.get("fast") else []
    spec = {
        "cases": ("ASSUMED", cases_json, ["Case definitions; every number is a modelling assumption."]),
        "policies": ("SIMULATED", policies_json, ["Policies decided by rules or optimisation on ASSUMED inputs."]),
        "results_base": ("SIMULATED", results_base_json, ["Base scenario set: correlated delays, no COD refusal."]),
        "frontier": ("SIMULATED", frontier_json, ["Refusal probability q has no public data (ATC-ASM-013); the frontier spans 0-1."]),
        "acceptance": ("SIMULATED", acceptance_json, ["Criteria frozen in protocol before results; reported regardless of outcome."]),
        "economics": ("SIMULATED", economics_json, ["Economics treatments run separately (E-A..E-E)."]),
        "domino": ("SIMULATED", domino_json, ["Stages 1-2 are REAL placeholders filled by the site (fill_from); stages 3-7 ASSUMED inputs; 8-10 SIMULATED."]),
        "convergence": ("SIMULATED", convergence_json, ["SAA sample size x seed convergence for P5."]),
        "stress": ("SIMULATED", stress_json, ["Policies fixed as decided; distributions shifted."]),
        "sensitivity": ("SIMULATED", sensitivity_json, ["Shortage penalties are invented; scaling shows which decisions depend on them."]),
    }
    files = []
    for fid, (prov, fn, notes) in spec.items():
        files.append(_write(out_dir, fid, _meta(fid, prov, sha, src, fast_note + notes, now), fn(R)))
    return files
