"""Single entry point: ``python -m atc.experiments.run_all [--fast]``.

Runs every experiment fixed by protocol/experiment_protocol_v2.yaml, writes raw results to engine/results/
and site JSON to site/data/model/ (full mode only, unless --site-dir is given), plus engine/RESULTS.md.
--fast is for CI: small N/S and coarse grids, written to engine/results/fast/ and never reported as results.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import yaml

from .. import policies as PL
from ..config import PROTOCOL_PATH, REPO_ROOT, RESULTS_DIR, SITE_MODEL_DIR, get_case
from ..economics import BASE, treatments_from_protocol
from ..evaluate import det_trajectory, evaluate
from ..metrics import paired, summarize
from ..optimise import solve
from ..scenarios import plan_scenario, sample

LOG = []


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    LOG.append(line)
    print(line, flush=True)


def protocol_sha256(path=PROTOCOL_PATH) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_protocol(path=PROTOCOL_PATH) -> dict:
    return yaml.safe_load(Path(path).read_text())


# ------------------------------------------------------------------ settings
def settings(proto: dict, fast: bool) -> dict:
    s = dict(
        S=proto["seeds"]["optimisation"]["S"], opt_seed=proto["seeds"]["optimisation"]["seed"],
        N=proto["seeds"]["evaluation"]["N"], ev_seed=proto["seeds"]["evaluation"]["seed"],
        conv_seeds=proto["seeds"]["convergence"]["seeds"], conv_S=proto["seeds"]["convergence"]["S_grid"],
        q_grid=proto["refusal"]["q_grid"], q_grid_p6r=proto["refusal"]["q_grid"],
        time_limit=proto["solver"]["time_limit_s"], threads=proto["solver"]["threads"],
        materiality=proto["frontier"]["materiality"], pen_mult=proto["penalty_sensitivity"]["multipliers"],
        econ=proto["economics"], stresses=proto["stress"]["scenarios"], cases=["A", "B"], fast=fast,
    )
    if fast:
        s.update(S=40, N=2000, conv_seeds=[101, 102], conv_S=[30], q_grid=[0.0, 0.3, 1.0],
                 q_grid_p6r=[0.0, 1.0], pen_mult=[0.5, 1.0],
                 econ=dict(proto["economics"], phi_grid=[0.0, 1.0], r_grid=[0.0, 1.0]))
    return s


# ------------------------------------------------------------------ helpers
def pol_record(case, pol, info=None, decided_under=""):
    return dict(route=pol["route"], air={k: v for k, v in pol["air"].items()}, diverted=PL.route_code(case, pol["route"]),
                decided_under=decided_under, solve=info)


class Evaluator:
    """Caches scenario sets; evaluates policies; keeps totals for paired differences."""

    def __init__(self, N, seed):
        self.N, self.seed = N, seed
        self.cache = {}

    def scen(self, case, q=0.0, refusal="independent", delays="correlated", key_extra=""):
        k = (case.id, q, refusal, delays, key_extra, json.dumps(case.lanes, sort_keys=True), case.demand_cv)
        if k not in self.cache:
            if len(self.cache) > 12:
                self.cache.pop(next(iter(self.cache)))
            self.cache[k] = sample(case, self.N, self.seed, delays=delays, q=q, refusal=refusal)
        return self.cache[k]

    @staticmethod
    def run(case, pols: dict, sc, econ=BASE, refs=("P2", "P2+")):
        res = {n: evaluate(case, p, sc, econ=econ) for n, p in pols.items()}
        out = {}
        for n, r in res.items():
            m = summarize(r)
            m["paired"] = {ref: paired(r["total"], res[ref]["total"]) for ref in refs if ref in res}
            out[n] = m
        return out, res


def build_policies(case, st):
    kw = dict(time_limit=st["time_limit"], threads=st["threads"])
    S, sd = st["S"], st["opt_seed"]
    P, rec = {}, {}
    P["P0"] = PL.p0(case); rec["P0"] = pol_record(case, P["P0"], None, "fixed")
    P["P2"] = PL.p2(case); rec["P2"] = pol_record(case, P["P2"], None, "rule on on-hand days of cover")
    P["P2+"] = PL.p2plus(case); rec["P2+"] = pol_record(case, P["P2+"], None, "rule on plan-date residual exposure")
    pol, info = PL.p3(case, **kw); P["P3"] = pol; rec["P3"] = pol_record(case, pol, info, "plan scenario (deterministic), lexicographic service")
    pol, info = PL.p4(case, **kw); P["P4"] = pol; rec["P4"] = pol_record(case, pol, info, "plan scenario (deterministic)")
    pol, info = PL.p5(case, S=S, seed=sd, **kw); P["P5"] = pol; rec["P5"] = pol_record(case, pol, info, f"{S} scenarios seed {sd}, every COD accepted")
    pol, info = PL.p6(case, S=S, seed=sd, **kw); P["P6"] = pol; rec["P6"] = pol_record(case, pol, info, f"{S} scenarios seed {sd}, every COD accepted, CVaR90")
    for pid, f, model in [("P5r(0.3,independent)", PL.p5, "independent"), ("P6r(0.3,independent)", PL.p6, "independent"),
                          ("P5r(0.3,correlated)", PL.p5, "correlated")]:
        pol, info = f(case, S=S, seed=sd, q=0.3, refusal=model, **kw)
        P[pid] = pol
        rec[pid] = pol_record(case, pol, info, f"{S} scenarios seed {sd}, {model} refusal q=0.3" + (", CVaR90" if pid.startswith("P6") else ""))
    return P, rec


# ------------------------------------------------------------------ experiments
def reproduction(st):
    A = get_case("A")
    out = {}
    p0 = PL.p0(A)
    r0, _ = det_trajectory(A, p0)
    out["P0_det_total"] = float(r0["total"][0])
    p4c, _ = solve(A, plan_scenario(A), integer_air=False, time_limit=st["time_limit"], threads=st["threads"])
    r4, _ = det_trajectory(A, p4c)
    out["P4_det_total"] = float(r4["total"][0])
    out["P4_policy"] = p4c
    ev = sample(A, 10000, 2026)
    pub = dict(route={"K1": "KF", "K2": "WAIT", "K3": "KF", "K4": "KF", "K5": "WAIT"}, air={"A_drill": 202.29, "C_LED": 62.91})
    out["P5_published_mean"] = float(evaluate(A, pub, ev)["total"].mean())
    p5c, _ = solve(A, sample(A, 300, 7), integer_air=False, time_limit=st["time_limit"], threads=st["threads"])
    out["P5_continuous_resolve"] = p5c
    out["P5_continuous_resolve_mean"] = float(evaluate(A, p5c, ev)["total"].mean())
    out["P2"] = PL.p2(A)
    out["P2+"] = PL.p2plus(A)
    p5r, _ = solve(A, sample(A, 300, 7, q=0.3), time_limit=st["time_limit"], threads=st["threads"])
    out["P5r_0.3_policy"] = p5r
    ev3 = sample(A, 10000, 2026, q=0.3)
    out["P5r_0.3_mean_under_0.3"] = float(evaluate(A, p5r, ev3)["total"].mean())
    out["P2_mean_under_0.3"] = float(evaluate(A, out["P2"], ev3)["total"].mean())
    checks = {
        "P5_published_mean_79654_pm1": abs(out["P5_published_mean"] - 79654) <= 1,
        "P0_det_202220": round(out["P0_det_total"]) == 202220,
        "P4_det_50644": round(out["P4_det_total"]) == 50644,
        "P5_continuous_route_K1K3K4": PL.route_code(A, p5c["route"]) == "K1,K3,K4",
        "P2_policy": out["P2"] == {"route": {"K1": "KF", "K2": "WAIT", "K3": "WAIT", "K4": "KF", "K5": "KF"}, "air": {"A_drill": 200, "C_LED": 300}},
        "P2plus_policy": out["P2+"] == {"route": {"K1": "KF", "K2": "KF", "K3": "WAIT", "K4": "WAIT", "K5": "KF"}, "air": {"A_drill": 100, "C_LED": 450}},
        "P5r_0.3_policy": PL.route_code(A, p5r["route"]) == "K1,K4,K5" and p5r["air"] == {"A_drill": 269, "C_LED": 95},
        "P5r_0.3_mean_107383_pm1": abs(out["P5r_0.3_mean_under_0.3"] - 107383) <= 1,
    }
    out["checks"] = checks
    assert all(checks.values()), checks
    return out


def stress_sets(case, st):
    """Returns {Sx: (case_variant, q, refusal)} per protocol."""
    out = {}
    for sid, spec in st["stresses"].items():
        c2, q, model = case, 0.0, "independent"
        if "KF" in spec:
            c2 = case.with_dists(lanes={"KF": spec["KF"]})
        if "WAIT" in spec:
            c2 = case.with_dists(lanes={"WAIT": spec["WAIT"]})
        if "demand_cv" in spec:
            c2 = case.with_dists(demand_cv=spec["demand_cv"])
        if "refusal" in spec:
            q, model = spec["refusal"]["q"], spec["refusal"]["model"]
        out[sid] = (c2, q, model)
    return out


def run_stress(case, P, ev, st, base_q=0.0, base_model="independent"):
    out = {}
    for sid, (c2, q, model) in stress_sets(case, st).items():
        if q == 0.0 and base_q > 0:  # refusal-base secondary: layer distribution stresses on the refusal base
            q, model = base_q, base_model
        rows, _ = Evaluator.run(c2, P, ev.scen(c2, q=q, refusal=model))
        out[sid] = rows
    return out


def acceptance(pid, base, stress, mat):
    """v1 and v2 for one policy given evaluated rows in base set and stress sets."""
    def v1_i(rows):
        p = rows[pid]["paired"]["P2"]
        return p["diff_mean"] + p["ci95_half"] < 0, p
    def v1_ii(rows):
        return rows[pid]["cvar95"] <= 1.05 * rows["P2"]["cvar95"]
    def H(rows):
        return "P2" if rows["P2"]["mean"] <= rows["P2+"]["mean"] else "P2+"
    def v2_i(rows):
        h = H(rows)
        p = rows[pid]["paired"][h]
        return (p["diff_mean"] + p["ci95_half"] < 0) and (-p["diff_mean"] >= mat * rows[h]["mean"]), p, h
    def v2_ii(rows):
        h = H(rows)
        return rows[pid]["cvar95"] <= 1.05 * rows[h]["cvar95"]

    b = base
    i1, p1 = v1_i(b)
    ii1 = v1_ii(b)
    iii1_detail = {s: dict(policy=b[pid]["fill_by_sku"][s], P2=b["P2"]["fill_by_sku"][s],
                           ok=b[pid]["fill_by_sku"][s] >= b["P2"]["fill_by_sku"][s] - 0.05) for s in b[pid]["fill_by_sku"]}
    iii1 = all(v["ok"] for v in iii1_detail.values())
    holds1 = {sid: bool(v1_i(r)[0] and v1_ii(r)) for sid, r in stress.items()}
    iv1 = sum(holds1.values()) >= 3
    v1 = dict(
        i=dict(passed=bool(i1), diff_mean=p1["diff_mean"], ci95_half=p1["ci95_half"], ref_mean=b["P2"]["mean"]),
        ii=dict(passed=bool(ii1), cvar95=b[pid]["cvar95"], ref_cvar95=b["P2"]["cvar95"], ratio=b[pid]["cvar95"] / b["P2"]["cvar95"]),
        iii=dict(passed=bool(iii1), by_sku=iii1_detail, threshold_pts=0.05),
        iv=dict(passed=bool(iv1), holds=holds1, n_hold=int(sum(holds1.values())), required=3,
                detail={sid: dict(diff_mean=r[pid]["paired"]["P2"]["diff_mean"], ci95_half=r[pid]["paired"]["P2"]["ci95_half"],
                                  cvar_ratio=r[pid]["cvar95"] / r["P2"]["cvar95"]) for sid, r in stress.items()}),
    )
    v1["passed"] = bool(i1 and ii1 and iii1 and iv1)
    i2, p2_, h = v2_i(b)
    ii2 = v2_ii(b)
    sku_ok = {s: dict(fill=f, ok=f >= 0.70) for s, f in b[pid]["fill_by_sku"].items()}
    overall_ok = b[pid]["fill"] >= b[h]["fill"] - 0.02
    iii2 = all(v["ok"] for v in sku_ok.values()) and overall_ok
    holds2, det2 = {}, {}
    for sid, r in stress.items():
        ok_i, pp, hh = v2_i(r)
        ok_ii = v2_ii(r)
        holds2[sid] = bool(ok_i and ok_ii)
        det2[sid] = dict(H=hh, H_mean=r[hh]["mean"], diff_mean=pp["diff_mean"], ci95_half=pp["ci95_half"],
                         rel_adv=-pp["diff_mean"] / r[hh]["mean"], cvar_ratio=r[pid]["cvar95"] / r[hh]["cvar95"],
                         i=bool(ok_i), ii=bool(ok_ii))
    iv2 = sum(holds2.values()) >= 3
    v2 = dict(
        reference_H=h,
        i=dict(passed=bool(i2), diff_mean=p2_["diff_mean"], ci95_half=p2_["ci95_half"], H_mean=b[h]["mean"],
               rel_adv=-p2_["diff_mean"] / b[h]["mean"], materiality=mat),
        ii=dict(passed=bool(ii2), cvar95=b[pid]["cvar95"], H_cvar95=b[h]["cvar95"], ratio=b[pid]["cvar95"] / b[h]["cvar95"]),
        iii=dict(passed=bool(iii2), sku=sku_ok, sku_floor=0.70, overall_fill=b[pid]["fill"], H_overall_fill=b[h]["fill"],
                 overall_ok=bool(overall_ok)),
        iv=dict(passed=bool(iv2), holds=holds2, n_hold=int(sum(holds2.values())), required=3, detail=det2),
    )
    v2["passed"] = bool(i2 and ii2 and iii2 and iv2)
    return dict(v1=v1, v2=v2)


def frontier(case, base_P, ev, st):
    kw = dict(time_limit=st["time_limit"], threads=st["threads"])
    out = {}
    for model in ["independent", "correlated"]:
        pts = []
        for q in st["q_grid"]:
            t0 = time.time()
            sc_opt = sample(case, st["S"], st["opt_seed"], q=q, refusal=model)
            p5r, i5 = solve(case, sc_opt, objective="mean", **kw)
            pols = {"P2": base_P["P2"], "P2+": base_P["P2+"], "P5": base_P["P5"], "P5r": p5r}
            p6r, i6 = None, None
            if q in st["q_grid_p6r"]:
                p6r, i6 = solve(case, sc_opt, objective="cvar", alpha=0.90, **kw)
                pols["P6r"] = p6r
            rows, res = Evaluator.run(case, pols, ev.scen(case, q=q, refusal=model))
            h = "P2" if rows["P2"]["mean"] <= rows["P2+"]["mean"] else "P2+"
            pr = paired(res["P5r"]["total"], res[h]["total"])
            rel = -pr["diff_mean"] / rows[h]["mean"]
            if pr["ci_high"] < 0 and rel >= st["materiality"]:
                label = "optimiser_material"
            elif pr["ci_low"] > 0:
                label = "heuristic_better"
            else:
                label = "no_material_difference"
            pt = dict(q=q, best_heuristic=h, P5r=pol_record(case, p5r, i5), P6r=pol_record(case, p6r, i6) if p6r else None,
                      eval={k: dict(mean=v["mean"], cvar95=v["cvar95"], fill=v["fill"], fill_by_sku=v["fill_by_sku"],
                                    sd=v["sd"]) for k, v in rows.items()},
                      paired_P5r_vs_best=pr, rel_advantage=rel, label=label,
                      paired_P6r_vs_best=paired(res["P6r"]["total"], res[h]["total"]) if p6r else None,
                      paired_P5_vs_best=paired(res["P5"]["total"], res[h]["total"]),
                      paired_P5r_vs_P2=paired(res["P5r"]["total"], res["P2"]["total"]))
            pts.append(pt)
            log(f"  frontier {case.id} {model} q={q}: P5r {pt['P5r']['diverted']} air {p5r['air']} "
                f"label={label} rel={rel:.4f} ({time.time() - t0:.1f}s)")
        labels = [p["label"] for p in pts]
        qs = [p["q"] for p in pts]
        q_star = None
        idx = None
        for k, lab in enumerate(labels):
            if lab != "optimiser_material":
                q_star, idx = qs[k], k
                break
        q_interp = None
        if idx is not None and idx > 0 and labels[idx - 1] == "optimiser_material":
            a0, a1 = pts[idx - 1]["rel_advantage"], pts[idx]["rel_advantage"]
            m = st["materiality"]
            if a0 != a1:
                q_interp = qs[idx - 1] + (m - a0) / (a1 - a0) * (qs[idx] - qs[idx - 1])
        out[model] = dict(points=pts, labels=labels, q_star_grid=q_star, q_star_interp=q_interp)
    return out


def economics(case, P, ev, st):
    kw = dict(time_limit=st["time_limit"], threads=st["threads"])
    treat = treatments_from_protocol(st["econ"])
    out = {}
    worlds = {"P5": (0.0, "independent"), "P5r(0.3,independent)": (0.3, "independent")}
    for oid, (q, model) in worlds.items():
        sc_opt = sample(case, st["S"], st["opt_seed"], q=q, refusal=model)
        sc_ev = ev.scen(case, q=q, refusal=model)
        untreated = P[oid]
        cache = {}
        exps = {}
        for eid, elist in treat.items():
            rows_e = []
            for e in elist:
                key = (e.acquisition, e.phi, e.terminal_weeks, e.residual)
                t0 = time.time()
                if key not in cache:
                    cache[key] = solve(case, sc_opt, objective="mean", econ=e, **kw)
                pol, info = cache[key]
                pols = {"P2": P["P2"], "P2+": P["P2+"], "untreated": untreated, "treated": pol}
                rows, _ = Evaluator.run(case, pols, sc_ev, econ=e, refs=("P2", "P2+", "untreated"))
                changed = PL.route_code(case, pol["route"]) != PL.route_code(case, untreated["route"])
                rows_e.append(dict(treatment=e.as_dict(), policy=pol_record(case, pol, info), diversion_changed=changed,
                                   air_units_total=int(sum(pol["air"].values())), rows=rows))
                log(f"  econ {case.id} {oid} {e.label}: {PL.route_code(case, pol['route'])} air {pol['air']} "
                    f"changed={changed} ({time.time() - t0:.1f}s)")
            exps[eid] = rows_e
        out[oid] = dict(world=dict(q=q, refusal=model), untreated=pol_record(case, untreated), experiments=exps)
    return out


def sensitivity(case, P, ev, st):
    kw = dict(time_limit=st["time_limit"], threads=st["threads"])
    out = {}
    for mlt in st["pen_mult"]:
        c2 = case.scaled_penalties(mlt)
        p5, info = PL.p5(c2, S=st["S"], seed=st["opt_seed"], **kw)
        p2p = PL.p2plus(c2)
        rows, _ = Evaluator.run(c2, {"P2": P["P2"], "P2+": p2p, "P5": p5}, ev.scen(c2))
        out[f"x{mlt}"] = dict(multiplier=mlt, P5=pol_record(c2, p5, info), P2plus=pol_record(c2, p2p), rows=rows)
        log(f"  sens {case.id} x{mlt}: P5 {PL.route_code(c2, p5['route'])} {p5['air']} | P2+ {PL.route_code(c2, p2p['route'])} {p2p['air']}")
    return out


def convergence(case, ev, st):
    kw = dict(time_limit=st["time_limit"], threads=st["threads"])
    sc = ev.scen(case)
    out = []
    for S in st["conv_S"]:
        for seed in st["conv_seeds"]:
            p, info = solve(case, sample(case, S, seed), objective="mean", **kw)
            r = evaluate(case, p, sc)["total"]
            out.append(dict(S=S, seed=seed, diverted=PL.route_code(case, p["route"]), air=p["air"],
                            oos_mean=float(r.mean()), seconds=info["seconds"]))
    log(f"  convergence {case.id}: {len(out)} solves")
    return out


def domino_extras(case, P, st):
    """Shadow value of one extra truck slot for the recommended plan (exploratory; in-sample objective)."""
    kw = dict(time_limit=st["time_limit"], threads=st["threads"])
    sc = sample(case, st["S"], st["opt_seed"], q=0.3, refusal="independent")
    p_base, i_base = solve(case, sc, **kw)
    p_plus, i_plus = solve(case, sc, kf_cap=case.kf_cap + 1, **kw)
    return dict(obj_base=i_base["obj"], obj_plus_one_slot=i_plus["obj"], shadow_value=i_base["obj"] - i_plus["obj"],
                policy_plus_one_slot=pol_record(case, p_plus, i_plus), policy_base=pol_record(case, p_base, i_base))


# ------------------------------------------------------------------ main
def run(fast=False, site_dir=None, results_dir=None, write_md=True):
    t_start = time.time()
    proto = load_protocol()
    sha = protocol_sha256()
    st = settings(proto, fast)
    results_dir = Path(results_dir) if results_dir else (RESULTS_DIR / "fast" if fast else RESULTS_DIR)
    results_dir.mkdir(parents=True, exist_ok=True)
    log(f"protocol sha256 {sha}; fast={fast}; N={st['N']} S={st['S']}")
    R = dict(protocol_sha256=sha, settings={k: v for k, v in st.items() if k != "stresses"}, fast=fast, cases={})
    t0 = time.time()
    R["reproduction"] = reproduction(st)
    log(f"reproduction checks passed ({time.time() - t0:.1f}s)")
    ev = Evaluator(st["N"], st["ev_seed"])
    timings = {}
    for cid in st["cases"]:
        case = get_case(cid)
        C = {}
        t0 = time.time()
        P, rec = build_policies(case, st)
        C["policies"] = rec
        log(f"case {cid}: policies built ({time.time() - t0:.1f}s): " + "; ".join(f"{k}={v['diverted']}|{v['air']}" for k, v in rec.items()))
        base_rows, _ = Evaluator.run(case, P, ev.scen(case))
        C["base"] = base_rows
        C["det"] = {}
        for pid, pol in P.items():
            r, traj = det_trajectory(case, pol)
            C["det"][pid] = dict(total=float(r["total"][0]), short_uw=float(r["short_uw"][0]), fill=float(r["fill"][0]),
                                 spend=float(r["spend"][0]), trajectory=traj)
        t0 = time.time()
        C["stress"] = run_stress(case, P, ev, st)
        timings[f"{cid}_stress"] = time.time() - t0
        acc_pids = ["P5", "P6", "P5r(0.3,independent)", "P6r(0.3,independent)"]
        C["acceptance"] = {pid: acceptance(pid, base_rows, C["stress"], st["materiality"]) for pid in acc_pids}
        # secondary: refusal base (independent q=0.3)
        rb_rows, _ = Evaluator.run(case, P, ev.scen(case, q=0.3, refusal="independent"))
        rb_stress = run_stress(case, P, ev, st, base_q=0.3, base_model="independent")
        C["acceptance_secondary_refusal_base"] = {pid: acceptance(pid, rb_rows, rb_stress, st["materiality"]) for pid in acc_pids}
        C["refusal_base_rows"] = rb_rows
        if cid == "A":
            # secondary: v1 with ORIGINAL S4 (independent 30%) incl. published continuous P5/P6
            Pv = dict(P)
            Pv["P5_published_cont"] = dict(route={"K1": "KF", "K2": "WAIT", "K3": "KF", "K4": "KF", "K5": "WAIT"}, air={"A_drill": 202.29, "C_LED": 62.91})
            Pv["P6_published_cont"] = dict(route={"K1": "KF", "K2": "WAIT", "K3": "KF", "K4": "KF", "K5": "WAIT"}, air={"A_drill": 280.51, "C_LED": 179.23})
            b_rows, _ = Evaluator.run(case, Pv, ev.scen(case))
            so = {}
            for sid, (c2, q, model) in stress_sets(case, st).items():
                if sid == "S4":
                    q, model = 0.3, "independent"
                so[sid], _ = Evaluator.run(c2, Pv, ev.scen(c2, q=q, refusal=model))
            C["acceptance_secondary_v1_original_S4"] = {pid: acceptance(pid, b_rows, so, st["materiality"])["v1"]
                                                        for pid in ["P5_published_cont", "P6_published_cont", "P5", "P6"]}
        log(f"case {cid}: base/stress/acceptance done")
        t0 = time.time()
        C["frontier"] = frontier(case, P, ev, st)
        timings[f"{cid}_frontier"] = time.time() - t0
        t0 = time.time()
        C["economics"] = economics(case, P, ev, st)
        timings[f"{cid}_economics"] = time.time() - t0
        t0 = time.time()
        C["sensitivity"] = sensitivity(case, P, ev, st)
        timings[f"{cid}_sensitivity"] = time.time() - t0
        t0 = time.time()
        C["convergence"] = convergence(case, ev, st)
        timings[f"{cid}_convergence"] = time.time() - t0
        if cid == "B":
            C["domino_extras"] = domino_extras(case, P, st)
            C["domino_eval"] = Evaluator.run(case, {"P2": P["P2"], "P5r(0.3,independent)": P["P5r(0.3,independent)"]},
                                             ev.scen(case, q=0.3, refusal="independent"))[0]
        R["cases"][cid] = C
    R["timings_s"] = {k: round(v, 1) for k, v in timings.items()}
    R["runtime_s"] = round(time.time() - t_start, 1)
    R["environment"] = env_info()
    raw = results_dir / "raw_results.json"
    raw.write_text(json.dumps(R, indent=1, default=_json_default))
    (results_dir / "run_log.txt").write_text("\n".join(LOG) + "\n")
    log(f"raw results -> {raw.relative_to(REPO_ROOT)}")
    from .. import export
    out_site = Path(site_dir) if site_dir else (results_dir / "site_model" if fast else SITE_MODEL_DIR)
    files = export.write_all(R, out_site)
    log(f"site JSON -> {out_site} ({len(files)} files)")
    if write_md and not fast:
        from . import results_md
        results_md.write(R, REPO_ROOT / "engine" / "RESULTS.md")
        log("engine/RESULTS.md written")
    log(f"total runtime {time.time() - t_start:.1f}s")
    return R


def env_info():
    import platform
    import pulp
    try:
        import highspy
        hv = getattr(highspy, "__version__", None)
    except Exception:  # pragma: no cover
        hv = None
    try:
        from importlib.metadata import version
        hv = hv or version("highspy")
    except Exception:  # pragma: no cover
        pass
    return dict(python=sys.version.split()[0], platform=platform.platform(), numpy=np.__version__,
                pulp=pulp.__version__, highspy=hv)


def _json_default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(type(o))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fast", action="store_true", help="CI mode: small N/S, coarse grids, not for reporting")
    ap.add_argument("--site-dir", default=None, help="override output dir for site JSON")
    ap.add_argument("--results-dir", default=None)
    ap.add_argument("--export-only", action="store_true",
                    help="re-export site JSON + RESULTS.md from an existing raw_results.json (no re-run)")
    a = ap.parse_args(argv)
    if a.export_only:
        rd = Path(a.results_dir) if a.results_dir else (RESULTS_DIR / "fast" if a.fast else RESULTS_DIR)
        R = json.loads((rd / "raw_results.json").read_text())
        assert R["protocol_sha256"] == protocol_sha256(), "raw results were produced under a different protocol"
        from .. import export
        out_site = Path(a.site_dir) if a.site_dir else (rd / "site_model" if a.fast else SITE_MODEL_DIR)
        export.write_all(R, out_site)
        if not a.fast:
            from . import results_md
            results_md.write(R, REPO_ROOT / "engine" / "RESULTS.md")
        print(f"re-exported from {rd / 'raw_results.json'}")
        return
    run(fast=a.fast, site_dir=a.site_dir, results_dir=a.results_dir)


if __name__ == "__main__":
    main()
