"""Scenario MIP (two-stage: routing + air freight decided now, inventory recourse per scenario). HiGHS via PuLP.

Refusal-aware: when the optimisation scenarios carry refusals (``sc['acc']``), a KF request for an E1/E2
container contributes its KF arrival/cost where accepted and its WAIT arrival/cost where refused. With q=0
this reduces exactly to the original ``case.solve`` formulation.
Objectives: 'mean' (risk-neutral SAA) or 'cvar' (Rockafellar-Uryasev CVaR_alpha of total cost).
"""
from __future__ import annotations

import time

import numpy as np
import pulp

from .config import WEEKS, T, Case
from .economics import BASE, Econ
from .eligibility import allowed_options


class SolveError(RuntimeError):
    pass


def _status_ok(m):
    return pulp.LpStatus[m.status] == "Optimal"


def solve(case: Case, sc: dict, objective: str = "mean", alpha: float = 0.90, integer_air: bool = True,
          econ: Econ = BASE, lexi_service: bool = False, time_limit: float = 120, threads: int = 4,
          kf_cap: int | None = None, gap_rel: float | None = None) -> tuple[dict, dict]:
    t0 = time.time()
    S = sc["n"]
    conts = list(case.containers)
    allowed = {c: allowed_options(case, c) for c in conts}
    dec = [c for c in conts if len(allowed[c]) > 1]
    forced = {c: allowed[c][0] for c in conts if len(allowed[c]) == 1}
    kf_cap = case.kf_cap if kf_cap is None else kf_cap
    m = pulp.LpProblem("atc", pulp.LpMinimize)
    y = {(c, o): pulp.LpVariable(f"y_{c}_{o}", cat="Binary") for c in dec for o in allowed[c]}
    for c in dec:
        m += pulp.lpSum(y[c, o] for o in allowed[c]) == 1
    n_forced_kf = sum(1 for o in forced.values() if o == "KF")
    m += pulp.lpSum(y[c, "KF"] for c in dec if (c, "KF") in y) + n_forced_kf <= kf_cap
    air_skus = case.air_skus
    air = {s: pulp.LpVariable(f"air_{s}", lowBound=0, cat="Integer" if integer_air else "Continuous")
           for s in air_skus}
    m += pulp.lpSum(air[s] * case.skus[s]["kg"] for s in air_skus) <= case.air_cap_kg
    first = pulp.lpSum(air[s] * (case.air_rate * case.skus[s]["kg"] + econ.acq_rate * case.skus[s]["v"])
                       for s in air_skus)

    # effective arrival week and cost per (container, option) per scenario
    eff_wk, eff_cost = {}, {}
    for c in conts:
        for o in allowed[c]:
            co = float(case.containers[c]["cost"][o])
            if o == "KF" and case.refusable(c):
                acc = sc["acc"][c]
                eff_wk[c, o] = np.where(acc, sc["wk"][c]["KF"], sc["wk"][c]["WAIT"])
                eff_cost[c, o] = np.where(acc, co, float(case.containers[c]["cost"]["WAIT"]))
            else:
                eff_wk[c, o] = np.asarray(sc["wk"][c][o])
                eff_cost[c, o] = np.full(S, co)
    forced_cost = np.zeros(S)
    for c, o in forced.items():
        forced_cost += eff_cost[c, o]
    air_wk = np.asarray(sc["air"])

    Ip, Im = {}, {}
    scost = []  # per-scenario recourse (+ route cost if cvar) expressions
    resid_on = econ.residual_rate > 0
    for i in range(S):
        terms = {}
        for s, v in case.skus.items():
            prev_p = prev_m = None
            for t in WEEKS:
                p_ = pulp.LpVariable(f"Ip_{i}_{s}_{t}", lowBound=0)
                n_ = pulp.LpVariable(f"Im_{i}_{s}_{t}", lowBound=0)
                Ip[i, s, t], Im[i, s, t] = p_, n_
                const = -float(sc["d"][s][i, t - 1]) + (float(v["oh"]) if t == 1 else 0.0)
                expr = {p_: 1.0, n_: -1.0}
                if prev_p is not None:
                    expr[prev_p] = expr.get(prev_p, 0.0) - 1.0
                    expr[prev_m] = expr.get(prev_m, 0.0) + 1.0
                for c in conts:
                    q = case.containers[c]["contents"].get(s, 0)
                    if not q:
                        continue
                    for o in allowed[c]:
                        if eff_wk[c, o][i] == t:
                            if c in forced:
                                const += q
                            else:
                                expr[y[c, o]] = expr.get(y[c, o], 0.0) - q
                if s in air and air_wk[i] == t:
                    expr[air[s]] = expr.get(air[s], 0.0) - 1.0
                m += pulp.LpConstraint(pulp.LpAffineExpression(expr), sense=pulp.LpConstraintEQ, rhs=const)
                prev_p, prev_m = p_, n_
                pc = v["p"] * (1.0 + (econ.terminal_weeks if t == T else 0.0))
                terms[p_] = v["h"]
                terms[n_] = pc
            if resid_on and s in air:
                # credit = rate*v*min(air_s, max(Ip_T - d_s, 0)) with complementarity on (Ip_T, Im_T)
                M = float(v["oh"] + sum(cv["contents"].get(s, 0) for cv in case.containers.values())
                          + case.air_cap_kg / v["kg"])
                Mm = float(sc["d"][s][i].sum()) + 1.0
                b = pulp.LpVariable(f"b_{i}_{s}", cat="Binary")
                cb = pulp.LpVariable(f"cb_{i}_{s}", cat="Binary")
                w = pulp.LpVariable(f"w_{i}_{s}", lowBound=0)
                z = pulp.LpVariable(f"z_{i}_{s}", lowBound=0)
                m += Ip[i, s, T] <= M * b
                m += Im[i, s, T] <= Mm * (1 - b)
                m += w <= Ip[i, s, T] - float(v["d"]) + M * (1 - cb)
                m += w <= M * cb
                m += z <= w
                m += z <= air[s]
                terms[z] = -econ.residual_rate * v["v"]
        scost.append(terms)

    mean_route = pulp.lpSum(float(eff_cost[c, o].mean()) * y[c, o] for (c, o) in y) + float(forced_cost.mean())

    def mean_obj():
        agg = {}
        for terms in scost:
            for var, coef in terms.items():
                agg[var] = agg.get(var, 0.0) + coef / S
        return first + mean_route + pulp.LpAffineExpression(agg)

    info = dict(objective=objective, S=S, integer_air=integer_air, econ=econ.as_dict(), kf_cap=kf_cap,
                time_limit=time_limit)
    solver = pulp.HiGHS(msg=False, timeLimit=time_limit, threads=threads, gapRel=gap_rel)
    if lexi_service:
        short = pulp.LpAffineExpression({Im[k]: 1.0 / S for k in Im})
        m.setObjective(short)
        m.solve(solver)
        if not _status_ok(m):
            raise SolveError(f"lexi stage 1: {pulp.LpStatus[m.status]}")
        best = pulp.value(short)
        m += short <= best + 1e-6 * max(1.0, abs(best))
        m.setObjective(mean_obj())
        info["lexi_best_short_uw"] = best
    elif objective == "mean":
        m.setObjective(mean_obj())
    elif objective == "cvar":
        eta = pulp.LpVariable("eta")
        u = [pulp.LpVariable(f"u_{i}", lowBound=0) for i in range(S)]
        for i in range(S):
            route_i = pulp.lpSum(float(eff_cost[c, o][i]) * y[c, o] for (c, o) in y) + float(forced_cost[i])
            m += u[i] >= first + route_i + pulp.LpAffineExpression(scost[i]) - eta
        m.setObjective(eta + pulp.lpSum(u) / ((1 - alpha) * S))
        info["alpha"] = alpha
    else:
        raise ValueError(objective)
    m.solve(solver)
    status = pulp.LpStatus[m.status]
    if status != "Optimal":
        raise SolveError(f"HiGHS status {status} (objective={objective}, S={S}, econ={econ.label})")
    route = dict(forced)
    for c in dec:
        for o in allowed[c]:
            if y[c, o].value() > 0.5:
                route[c] = o
    route = {c: route[c] for c in conts}
    if integer_air:
        air_out = {s: int(round(air[s].value())) for s in air_skus}
    else:
        air_out = {s: round(float(air[s].value()), 2) + 0.0 for s in air_skus}
    info.update(status=status, obj=float(pulp.value(m.objective)), seconds=round(time.time() - t0, 2))
    return dict(route=route, air=air_out), info
