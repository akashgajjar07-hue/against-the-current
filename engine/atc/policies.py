"""Policy ladder (ATC-DEC-022). Every policy passes through the eligibility gate.

P0   fixed routing: every decidable container keeps contracted routing (WAIT), no air.
P2   rule (report Section 13, written before results): divert decidable containers in order of lowest days of
     cover (on-hand / weekly demand, min over the SKUs in the box), ties broken by cargo value (desc), up to the
     truck slots left after gate-forced hauls. Then air-freight one week of demand for air-able SKUs with cover
     < 2 weeks, in the same priority order (cover asc, unit value desc), capped by the allotment.
P2+  residual-exposure rule: exactly review_tests.p2plus (greedy one-at-a-time diversion on plan-date
     penalty-weighted shortage net of extra cost; then air for residual peak backlog, highest penalty/kg first,
     only if p > air_rate*kg/6).
P3   service-protect: lexicographic min unit-weeks short (plan scenario), then cost.
P4   deterministic MIP on the plan scenario (integer air).
P5   SAA mean MIP (S scenarios, seed 7, no refusal, integer air).
P5r(q)  refusal-aware SAA mean MIP: optimisation scenarios carry refusal with prob q (model independent|correlated).
P6   SAA CVaR90 MIP; P6r(q) refusal-aware CVaR90.
"""
from __future__ import annotations

import math

from .config import WEEKS, Case
from .eligibility import allowed_options, apply_gate, check_policy
from .optimise import solve
from .scenarios import plan_scenario, sample

POLICY_META = {
    "P0": dict(label="Fixed routing", family="reference",
               description="Keep every decidable container on contracted routing; no air freight."),
    "P2": dict(label="Planner rule (days of cover)", family="rule",
               description="Divert lowest days-of-cover boxes first (ties: cargo value) up to the truck slots; "
                           "air-freight one week of demand for air-able SKUs with cover under 2 weeks."),
    "P2+": dict(label="Residual-exposure rule", family="rule",
                description="Divert one box at a time while plan-date shortage avoided exceeds extra cost; then "
                            "air-freight the remaining peak backlog, highest penalty per kg first."),
    "P3": dict(label="Service-protect MIP", family="optimiser",
               description="Minimise unit-weeks short on the plan, then cost (deterministic, lexicographic)."),
    "P4": dict(label="Deterministic MIP", family="optimiser",
               description="Minimise modelled cost on planning dates and average demand."),
    "P5": dict(label="Stochastic MIP (mean)", family="optimiser",
               description="Minimise mean modelled cost over 300 sampled scenarios; assumes every COD accepted."),
    "P5r": dict(label="Refusal-aware stochastic MIP", family="optimiser",
                description="As P5 but each COD request may be refused with probability q."),
    "P6": dict(label="Risk-averse MIP (CVaR90)", family="optimiser",
               description="Minimise CVaR90 of modelled cost over 300 scenarios; assumes every COD accepted."),
    "P6r": dict(label="Refusal-aware risk-averse MIP", family="optimiser",
                description="As P6 but each COD request may be refused with probability q."),
}


def p0(case: Case) -> dict:
    return check_policy(case, dict(route={c: "WAIT" for c in case.containers if case.decidable(c)}, air={}))


def _cover(case, s):
    return case.skus[s]["oh"] / case.skus[s]["d"]


def p2(case: Case) -> dict:
    dec = [c for c in case.containers if len(allowed_options(case, c)) > 1]
    def key(c):
        cont = case.containers[c]["contents"]
        cover = min(_cover(case, s) for s in cont)
        value = sum(q * case.skus[s]["v"] for s, q in cont.items())
        return (cover, -value)
    slots = case.kf_slots_for_decisions()
    order = sorted(dec, key=key)
    route = {c: "WAIT" for c in dec}
    for c in order[:max(slots, 0)]:
        route[c] = "KF"
    air, kg_left = {}, case.air_cap_kg
    for s in sorted(case.air_skus, key=lambda s: (_cover(case, s), -case.skus[s]["v"])):
        if _cover(case, s) < 2:
            u = min(case.skus[s]["d"], int(kg_left // case.skus[s]["kg"]))
            if u > 0:
                air[s] = int(u)
                kg_left -= u * case.skus[s]["kg"]
    return check_policy(case, dict(route=route, air=air))


def _det_short(case: Case, route: dict, air: dict):
    """Deterministic (plan) penalty-weighted shortage and peak backlog per SKU (review_tests.det_short)."""
    full = apply_gate(case, route)
    pen = 0.0
    peak = {}
    for s, v in case.skus.items():
        inv = v["oh"]
        pk = 0
        for t in WEEKS:
            arr = sum(case.containers[c]["contents"].get(s, 0) for c, o in full.items()
                      if case.plan_weeks[case.containers[c]["lanes"][o]] == t)
            if case.plan_weeks["AIR"] == t:
                arr += air.get(s, 0)
            inv += arr - v["d"]
            pen += v["p"] * max(-inv, 0)
            pk = max(pk, -inv)
        peak[s] = pk
    return pen, peak


def p2plus(case: Case) -> dict:
    dec = [c for c in case.containers if len(allowed_options(case, c)) > 1]
    route = {c: "WAIT" for c in dec}
    for _ in range(case.kf_slots_for_decisions()):
        base, _ = _det_short(case, route, {})
        best = None
        for k in dec:
            if route[k] == "KF":
                continue
            r2 = dict(route)
            r2[k] = "KF"
            extra = case.containers[k]["cost"]["KF"] - case.containers[k]["cost"]["WAIT"]
            gain = base - _det_short(case, r2, {})[0] - extra
            if best is None or gain > best[0]:
                best = (gain, k)
        if best is None or best[0] <= 0:
            break
        route[best[1]] = "KF"
    _, peak = _det_short(case, route, {})
    air, kg_left = {}, case.air_cap_kg
    for s in sorted(case.air_skus, key=lambda s: -case.skus[s]["p"] / case.skus[s]["kg"]):
        u = min(math.ceil(peak[s]), int(kg_left // case.skus[s]["kg"]))
        if u > 0 and case.skus[s]["p"] * 1 > case.air_rate * case.skus[s]["kg"] / 6:
            air[s] = int(u)
            kg_left -= u * case.skus[s]["kg"]
    return check_policy(case, dict(route=route, air=air))


def p3(case: Case, **kw):
    pol, info = solve(case, plan_scenario(case), lexi_service=True, **kw)
    return pol, info


def p4(case: Case, **kw):
    return solve(case, plan_scenario(case), **kw)


def p5(case: Case, S=300, seed=7, q=0.0, refusal="independent", **kw):
    return solve(case, sample(case, S, seed, q=q, refusal=refusal), objective="mean", **kw)


def p6(case: Case, S=300, seed=7, q=0.0, refusal="independent", alpha=0.90, **kw):
    return solve(case, sample(case, S, seed, q=q, refusal=refusal), objective="cvar", alpha=alpha, **kw)


def route_code(case: Case, route: dict) -> str:
    """Compact route string over decidable containers, e.g. 'K1,K4,K5' diverted."""
    div = [c for c in case.containers if case.decidable(c) and route.get(c) == "KF"]
    return ",".join(div) if div else "none"
