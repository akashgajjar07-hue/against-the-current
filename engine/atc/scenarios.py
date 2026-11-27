"""Scenario generation (all distributions ASSUMED; outputs SIMULATED).

Random-stream order (fixed, so that Case A reproduces ``case.sample`` / ``review_tests.sample_pc`` exactly):
  1. delays  - correlated: one draw per lane WAIT(n), KF(n)    [case.sample order]
               independent: for each container in case order: WAIT(n), KF(n)   [review_tests order]
  2. AIR(n)
  3. demand per SKU in case order, normal(d, cv*d, (n,T)) clipped at 0
  4. per-container uniforms U_c(n) in case order       (independent refusal; = review_tests ``acc``)
  5. per-group uniforms U_g(n) in group order           (correlated refusal)
  6. INGULF lane (Case B only): correlated -> one draw; independent -> one per container using it
A COD request is ACCEPTED iff U < 1 - q. Same uniforms for every q (common random numbers, monotone in q).
q = 0 => every request accepted => identical to the no-refusal evaluation.
"""
from __future__ import annotations

import numpy as np

from .config import T, Case

REFUSAL_MODELS = ("independent", "correlated")


def _draw(rng, dist, size):
    k = np.array(list(dist))
    p = np.array(list(dist.values()))
    return rng.choice(k, size=size, p=p)


def sample(case: Case, n: int, seed: int, delays: str = "correlated", q: float = 0.0,
           refusal: str = "independent") -> dict:
    assert delays in ("correlated", "independent")
    assert refusal in REFUSAL_MODELS
    rng = np.random.default_rng(seed)
    conts = list(case.containers)
    lane_draw = {}
    per_cont = {}
    if delays == "correlated":
        lane_draw["WAIT"] = _draw(rng, case.lanes["WAIT"], n)
        lane_draw["KF"] = _draw(rng, case.lanes["KF"], n)
    else:
        for c in conts:
            per_cont[c] = {"WAIT": _draw(rng, case.lanes["WAIT"], n), "KF": _draw(rng, case.lanes["KF"], n)}
    air = _draw(rng, case.lanes["AIR"], n)
    dem = {s: np.clip(rng.normal(v["d"], case.demand_cv * v["d"], size=(n, T)), 0, None)
           for s, v in case.skus.items()}
    u_c = {c: rng.random(n) for c in conts}
    groups = case.groups()
    u_g = {g: rng.random(n) for g in groups}
    if "INGULF" in case.lanes:
        users = [c for c in conts if "INGULF" in case.containers[c]["lanes"].values()]
        if delays == "correlated":
            lane_draw["INGULF"] = _draw(rng, case.lanes["INGULF"], n)
        else:
            for c in users:
                per_cont.setdefault(c, {})["INGULF"] = _draw(rng, case.lanes["INGULF"], n)
    wk = {}
    for c in conts:
        wk[c] = {}
        for o, lane in case.containers[c]["lanes"].items():
            wk[c][o] = lane_draw[lane] if delays == "correlated" else per_cont[c][lane]
        # the fallback lane on refusal is always the contracted (WAIT) lane
        if "WAIT" not in wk[c]:
            wk[c]["WAIT"] = lane_draw["WAIT"] if delays == "correlated" else per_cont[c]["WAIT"]
    if refusal == "independent":
        u = u_c
    else:
        u = {c: u_g[case.containers[c]["group"]] for c in conts}
    acc = {c: (u[c] < 1.0 - q) if case.refusable(c) else np.ones(n, dtype=bool) for c in conts}
    return dict(n=n, wk=wk, air=air, d=dem, acc=acc, meta=dict(seed=seed, delays=delays, q=q, refusal=refusal))


def plan_scenario(case: Case) -> dict:
    """Single deterministic scenario: planning weeks, nominal demand, every COD accepted."""
    wk = {c: {o: np.array([case.plan_weeks[lane]]) for o, lane in v["lanes"].items()}
          for c, v in case.containers.items()}
    for c in wk:
        wk[c].setdefault("WAIT", np.array([case.plan_weeks["WAIT"]]))
    return dict(n=1, wk=wk, air=np.array([case.plan_weeks["AIR"]]),
                d={s: np.full((1, T), float(v["d"])) for s, v in case.skus.items()},
                acc={c: np.ones(1, dtype=bool) for c in case.containers},
                meta=dict(seed=None, delays="plan", q=0.0, refusal="none"))
