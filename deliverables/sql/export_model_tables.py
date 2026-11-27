"""Flatten the engine's model JSON (site/data/model/*.json) into tidy CSV tables for DuckDB and Power BI.

Provenance: the importer (Meridian Gulf Trading LLC, KEZAD) is FICTIONAL. Input tables (dim_sku, dim_container,
bridge_container_sku, dim_case) are ASSUMED; result tables (fact_*) are SIMULATED. Nothing here measures savings.
Every value is copied from the JSON; nothing is typed by hand.

Writes: deliverables/sql/model_tables/*.csv and a copy in deliverables/powerbi/data/.
Run:    uv run python deliverables/sql/export_model_tables.py
"""
from __future__ import annotations

import csv
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MODEL = REPO / "site" / "data" / "model"
OUT = HERE / "model_tables"
PBI = REPO / "deliverables" / "powerbi" / "data"


def load(name):
    with open(MODEL / f"{name}.json", encoding="utf-8") as f:
        return json.load(f)


def write(name, rows, cols):
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.csv"
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c) for c in cols})
    return p, len(rows)


def air_units(air, sku):
    return int(air.get(sku, 0) or 0)


def main():
    cases = load("cases")["data"]
    pols = load("policies")["data"]
    res = load("results_base")["data"]
    front = load("frontier")["data"]
    stress = load("stress")["data"]
    written = []

    # ---- dimensions (ASSUMED)
    dim_case, dim_sku, dim_cont, bridge = [], [], [], []
    for cid, c in cases["cases"].items():
        dim_case.append(dict(case_id=cid, label=c["label"], horizon_weeks=c["horizon_weeks"],
                             truck_slots=c["truck_slots"], truck_slots_forced=c["truck_slots_forced"],
                             air_rate_aed_per_kg=c["air"]["rate_aed_per_kg"], air_allotment_kg=c["air"]["allotment_kg"],
                             demand_cv=c["demand_cv"], plan_week_wait=c["plan_weeks"]["WAIT"],
                             plan_week_kf=c["plan_weeks"]["KF"], plan_week_air=c["plan_weeks"]["AIR"],
                             provenance="ASSUMED"))
        for s in c["skus"]:
            dim_sku.append(dict(case_id=cid, sku_id=s["id"], name=s["name"], weekly_demand=s["weekly_demand"],
                                on_hand=s["on_hand"], unit_value_aed=s["unit_value"], penalty_aed=s["penalty"],
                                holding_aed=s["holding"], air_kg_per_unit=s["air_kg_per_unit"],
                                air_able=s["air_able"], provenance="ASSUMED"))
        for k in c["containers"]:
            dim_cont.append(dict(case_id=cid, container_id=k["id"], carrier=k["carrier"], vessel=k["vessel"],
                                 refusal_group=k["refusal_group"], eligibility_state=k["eligibility_state"],
                                 state_label=k["state_label"], options_allowed="|".join(k["options_allowed"]),
                                 decidable=k["decidable"], refusal_applies=k["refusal_applies"],
                                 cost_wait_aed=k["option_costs"].get("WAIT"), cost_kf_aed=k["option_costs"].get("KF"),
                                 provenance="ASSUMED"))
            for s, u in k["contents"].items():
                bridge.append(dict(case_id=cid, container_id=k["id"], sku_id=s, units=u, provenance="ASSUMED"))
    written.append(write("dim_case", dim_case, list(dim_case[0])))
    written.append(write("dim_sku", dim_sku, list(dim_sku[0])))
    written.append(write("dim_container", dim_cont, list(dim_cont[0])))
    written.append(write("bridge_container_sku", bridge, list(bridge[0])))

    # ---- policies
    order = {p: i for i, p in enumerate(pols["policy_order"])}
    dim_pol, route = [], []
    for cid, plist in pols["cases"].items():
        for p in plist:
            dim_pol.append(dict(case_id=cid, policy_id=p["id"], policy_order=order.get(p["id"]), label=p["label"],
                                family=p["family"], decided_under=p["decided_under"], description=p["description"],
                                diverted=",".join(p["diverted"]) or "none",
                                air_drill_units=air_units(p["air"], "A_drill"), air_led_units=air_units(p["air"], "C_LED"),
                                provenance="SIMULATED" if p["family"] == "optimiser" else "ASSUMED"))
            for k, o in p["route"].items():
                route.append(dict(case_id=cid, policy_id=p["id"], container_id=k, option=o))
    written.append(write("dim_policy", dim_pol, list(dim_pol[0])))
    written.append(write("fact_policy_route", route, list(route[0])))

    # ---- base results (SIMULATED)
    ss = res["scenario_set"]
    fres, fsku, fpair, ftraj = [], [], [], []
    for cid, c in res["cases"].items():
        for pid, m in c["policies"].items():
            d = m["deterministic"]
            fres.append(dict(case_id=cid, policy_id=pid, scenario_delays=ss["delays"], refusal_q=ss["refusal_q"],
                             n=ss["N"], seed=ss["seed"], mean_aed=m["mean"], sd_aed=m["sd"], p50_aed=m["p50"],
                             var95_aed=m["var95"], cvar95_aed=m["cvar95"], se_mean_aed=m["se_mean"], fill=m["fill"],
                             short_unit_weeks=m["short_unit_weeks"], spend_aed=m["spend"],
                             air_freight_aed=m["air_freight"], det_total_aed=d["total"],
                             det_short_unit_weeks=d["short_unit_weeks"], det_fill=d["fill"], provenance="SIMULATED"))
            for s, f in m["fill_by_sku"].items():
                fsku.append(dict(case_id=cid, policy_id=pid, sku_id=s, fill=f,
                                 p_any_short=m.get("p_any_short", {}).get(s), provenance="SIMULATED"))
            for comp, pr in m["paired"].items():
                fpair.append(dict(case_id=cid, policy_id=pid, comparator=comp, **pr, provenance="SIMULATED"))
            for s, row in d["trajectory"].items():
                for w, x in enumerate(row, start=1):
                    ftraj.append(dict(case_id=cid, policy_id=pid, sku_id=s, week=w, net_inventory=x,
                                      provenance="SIMULATED"))
    written.append(write("fact_results", fres, list(fres[0])))
    written.append(write("fact_fill_by_sku", fsku, list(fsku[0])))
    written.append(write("fact_paired", fpair, ["case_id", "policy_id", "comparator", "diff_mean", "ci95_half",
                                                "ci_low", "ci_high", "p_better", "provenance"]))
    written.append(write("fact_trajectory", ftraj, list(ftraj[0])))

    # ---- refusal frontier (SIMULATED)
    fpts, fev = [], []
    for cid, c in front["cases"].items():
        for model, fm in c["models"].items():
            for pt in fm["points"]:
                pr = pt["paired_P5r_vs_best"]
                fpts.append(dict(case_id=cid, refusal_model=model, q=pt["q"], best_heuristic=pt["best_heuristic"],
                                 label=pt["label"], rel_advantage=pt["rel_advantage"], p5r_minus_best_aed=pr["diff_mean"],
                                 ci95_half=pr["ci95_half"], ci_low=pr["ci_low"], ci_high=pr["ci_high"],
                                 p_better=pr["p_better"], p5r_diverted=pt["P5r"]["diverted"] or "none",
                                 p5r_air_drill=air_units(pt["P5r"]["air"], "A_drill"),
                                 p5r_air_led=air_units(pt["P5r"]["air"], "C_LED"),
                                 p6r_diverted=pt["P6r"]["diverted"] or "none",
                                 q_star_grid=fm["q_star_grid"], q_star_interp=fm["q_star_interp"],
                                 provenance="SIMULATED"))
                for role, e in pt["eval"].items():
                    fev.append(dict(case_id=cid, refusal_model=model, q=pt["q"], policy_role=role, mean_aed=e["mean"],
                                    cvar95_aed=e["cvar95"], fill=e["fill"], provenance="SIMULATED"))
    written.append(write("fact_frontier_point", fpts, list(fpts[0])))
    written.append(write("fact_frontier_eval", fev, list(fev[0])))

    # ---- stress (SIMULATED)
    fst = []
    for cid, c in stress["cases"].items():
        for sid, block in c.items():
            for pid, m in block.items():
                fst.append(dict(case_id=cid, stress_id=sid, stress_label=stress["scenarios"].get(sid), policy_id=pid,
                                mean_aed=m["mean"], cvar95_aed=m["cvar95"], fill=m["fill"], provenance="SIMULATED"))
    written.append(write("fact_stress", fst, list(fst[0])))

    PBI.mkdir(parents=True, exist_ok=True)
    for p, _ in written:
        shutil.copy2(p, PBI / p.name)
    for p, n in written:
        print(f"  {p.relative_to(REPO)}  ({n} rows)")
    print(f"wrote {len(written)} model tables (copied to {PBI.relative_to(REPO)}/). "
          "Inputs ASSUMED, results SIMULATED, importer FICTIONAL.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
