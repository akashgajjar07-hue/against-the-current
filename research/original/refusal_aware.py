"""Refusal-aware SAA: optimiser is told each COD request is accepted with prob 0.7 (ASSUMED). Run: python -I refusal_aware.py"""
import sys, json, numpy as np, pulp
sys.path.insert(0, "/home/claude/scratch_case")
import case, review_tests as rt
from case import SKU, CONT, OPTS, WEEKS, T
def solve_pc(sc, S, integer_air=True):
    m = pulp.LpProblem("r", pulp.LpMinimize)
    y = {(k, o): pulp.LpVariable(f"y_{k}_{o}", cat="Binary") for k in CONT for o in OPTS}
    air = {s: pulp.LpVariable(f"a_{s}", lowBound=0, cat="Integer") for s in SKU if SKU[s]["kg"]}
    for k in CONT: m += pulp.lpSum(y[k, o] for o in OPTS) == 1
    m += pulp.lpSum(y[k, "KF"] for k in CONT) <= case.KF_CAP
    m += pulp.lpSum(air[s] * SKU[s]["kg"] for s in air) <= case.AIR_CAP_KG
    first = pulp.lpSum(air[s] * case.AIR_RATE * SKU[s]["kg"] for s in air)
    sc_cost = []
    for i in range(S):
        terms = []
        for k in CONT:
            terms += [y[k, "WAIT"] * case.WAIT_COST, y[k, "KF"] * (case.KF_COST if sc["acc"][k][i] else case.WAIT_COST)]
        for s, v in SKU.items():
            prev = v["oh"]
            for t in WEEKS:
                Ip = pulp.LpVariable(f"p{i}_{s}_{t}", lowBound=0); Im = pulp.LpVariable(f"m{i}_{s}_{t}", lowBound=0)
                arr = 0
                for k in CONT:
                    q = CONT[k].get(s, 0)
                    if not q: continue
                    if sc["wk"][k]["WAIT"][i] == t: arr += q * y[k, "WAIT"]
                    kfw = sc["wk"][k]["KF"][i] if sc["acc"][k][i] else sc["wk"][k]["WAIT"][i]
                    if kfw == t: arr += q * y[k, "KF"]
                if s in air and sc["air"][i] == t: arr += air[s]
                m += Ip - Im == prev + arr - sc["d"][s][i, t - 1]; prev = Ip - Im
                terms += [v["h"] * Ip, v["p"] * Im]
        sc_cost.append(pulp.lpSum(terms))
    m.setObjective(first + pulp.lpSum(sc_cost) / S)
    m.solve(pulp.HiGHS(msg=False, timeLimit=300))
    return dict(route={k: o for k in CONT for o in OPTS if y[k, o].value() > .5}, air={s: round(air[s].value()) for s in air}), pulp.LpStatus[m.status]
opt = rt.sample_pc(300, 7, accept_p=0.7)
pol, st = solve_pc(opt, 300)
print(st, pol)
P = dict(rt.P); P["P2plus_residual"] = rt.p2plus(); P["P5r_refusal_aware"] = pol
for k in ["P0_fixed_routing", "P3_service_protect", "P4_det_MIP", "P6_SAA_CVaR90"]: P.pop(k, None)
rows_ref = rt.table(P, rt.sample_pc(10000, 2026, accept_p=0.7)); rt.show("Evaluated WITH 30% refusal", rows_ref)
rows_base = rt.table(P, rt.sample_pc(10000, 2026)); rt.show("Evaluated with NO refusal", rows_base)
json.dump(dict(policy=pol, with_refusal=rows_ref, no_refusal=rows_base), open("refusal_results.json", "w"), indent=1)
