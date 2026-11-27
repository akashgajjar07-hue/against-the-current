"""Vectorised Monte Carlo evaluation of a FIXED policy (outputs SIMULATED).

Per-container arrivals. A change-of-destination (KF) request for an E1/E2 container that is refused stays on
contracted routing: it arrives on its WAIT week and pays the WAIT cost (no COD fee charged on refusal).
"""
from __future__ import annotations

import numpy as np

from .config import WEEKS, Case
from .economics import BASE, Econ, residual_credit
from .eligibility import apply_gate


def effective(case: Case, policy: dict, sc: dict):
    """Per container: (arrival-week array, logistics-cost array) after applying refusal."""
    n = sc["n"]
    route = apply_gate(case, policy["route"])
    out = {}
    for c, o in route.items():
        cost_o = case.containers[c]["cost"][o]
        if o == "KF" and case.refusable(c):
            acc = sc["acc"][c]
            wk = np.where(acc, sc["wk"][c]["KF"], sc["wk"][c]["WAIT"])
            cost = np.where(acc, float(cost_o), float(case.containers[c]["cost"]["WAIT"]))
        else:
            wk = sc["wk"][c][o]
            cost = np.full(n, float(cost_o))
        out[c] = (wk, cost)
    return route, out


def evaluate(case: Case, policy: dict, sc: dict, econ: Econ = BASE, keep_traj: bool = False) -> dict:
    n = sc["n"]
    route, eff = effective(case, policy, sc)
    air = {s: float(u) for s, u in policy["air"].items() if u}
    logistics = np.zeros(n)
    for c, (_, cost) in eff.items():
        logistics += cost
    air_freight = float(sum(u * case.air_rate * case.skus[s]["kg"] for s, u in air.items()))
    acq = float(sum(u * econ.acq_rate * case.skus[s]["v"] for s, u in air.items()))
    total = logistics + air_freight + acq
    hold = np.zeros(n)
    pen = np.zeros(n)
    term = np.zeros(n)
    resid = np.zeros(n)
    short_uw = np.zeros(n)
    served = np.zeros(n)
    dem_tot = np.zeros(n)
    fill_by_sku, short_by_sku, traj = {}, {}, {}
    for s, v in case.skus.items():
        inv = np.full(n, float(v["oh"]))
        sv = np.zeros(n)
        dt = np.zeros(n)
        ssum = np.zeros(n)
        rows = []
        for t in WEEKS:
            arr = np.zeros(n)
            for c, (wk, _) in eff.items():
                q = case.containers[c]["contents"].get(s, 0)
                if q:
                    arr += q * (wk == t)
            if air.get(s):
                arr += air[s] * (sc["air"] == t)
            d = sc["d"][s][:, t - 1]
            sv += np.minimum(d, np.maximum(inv + arr, 0))
            dt += d
            inv = inv + arr - d
            hold += v["h"] * np.maximum(inv, 0)
            pen += v["p"] * np.maximum(-inv, 0)
            ssum += np.maximum(-inv, 0)
            if keep_traj:
                rows.append(inv.copy())
        if econ.terminal_weeks:
            term += econ.terminal_weeks * v["p"] * np.maximum(-inv, 0)
        resid += residual_credit(case, s, inv, air.get(s, 0.0), econ)
        fill_by_sku[s] = sv / dt
        short_by_sku[s] = ssum
        short_uw += ssum
        served += sv
        dem_tot += dt
        if keep_traj:
            traj[s] = np.stack(rows, axis=1)
    total = total + hold + pen + term - resid
    return dict(total=total, logistics=logistics, air_freight=air_freight, acquisition=acq,
                spend=logistics + air_freight, hold=hold, pen=pen, terminal=term, residual=resid,
                short_uw=short_uw, fill=served / dem_tot, fill_by_sku=fill_by_sku, short_by_sku=short_by_sku,
                route=route, traj=traj if keep_traj else None)


def det_trajectory(case: Case, policy: dict, econ: Econ = BASE):
    """Deterministic plan evaluation + end-of-week net inventory per SKU (planning weeks, nominal demand)."""
    from .scenarios import plan_scenario
    r = evaluate(case, policy, plan_scenario(case), econ=econ, keep_traj=True)
    traj = {s: [round(float(x), 2) for x in r["traj"][s][0]] for s in case.skus}
    return r, traj
