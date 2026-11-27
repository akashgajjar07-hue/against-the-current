"""Against the Current - worked case (ALL INPUTS ASSUMED/SIMULATED, fictional distributor).
Weekly-bucket inventory + container response MIP, Monte Carlo evaluation, SAA and CVaR variants.
Run: python -I case.py
"""
import itertools, json
import numpy as np
import pulp

AED_PER_USD = 3.6725  # UAE dirham peg
T = 8  # weeks
WEEKS = range(1, T + 1)

# ---------------- SKUs (ASSUMED) ----------------
SKU = {
    #     demand/wk, on-hand, unit value AED, shortage pen AED/unit-wk, air kg/unit (None = not air-able)
    "A_drill":  dict(d=200,  oh=300,  v=250, p=60, kg=3.0),
    "B_adhes":  dict(d=1000, oh=2500, v=20,  p=4,  kg=None),
    "C_LED":    dict(d=400,  oh=600,  v=60,  p=15, kg=2.0),
}
H_RATE = 0.004  # holding cost per unit-week as share of value (~20%/yr)
for s in SKU.values():
    s["h"] = H_RATE * s["v"]

# ---------------- Containers (40ft, ASSUMED) ----------------
CONT = {
    "K1": {"A_drill": 800},
    "K2": {"B_adhes": 2000},
    "K3": {"B_adhes": 2000},
    "K4": {"C_LED": 1600},
    "K5": {"A_drill": 400, "C_LED": 800},
}
# ---------------- Options ----------------
# WAIT: keep contracted routing to Khalifa/KEZAD; storage-in-transit beyond 14 free days at USD25/TEU/day (Maersk Hormuz advisory figure),
#       assumed 21 chargeable days * 2 TEU, + normal drayage Khalifa->KEZAD AED 600 (ASSUMED)
WAIT_COST = round(21 * 2 * 25 * AED_PER_USD) + 600
# KF: change of destination to Khor Fakkan + bonded truck to KEZAD: COD fee 1800 + truck 2800 + extra handling/customs/docs 1200 (ALL ASSUMED)
KF_COST = 1800 + 2800 + 1200
KF_CAP = 3          # containers that can get truck slots in window (ASSUMED)
AIR_RATE = 18.0     # AED per chargeable kg (ASSUMED disrupted air rate)
AIR_CAP_KG = 1200   # kg allotment (ASSUMED)
PLAN = dict(WAIT=6, KF=3, AIR=2)  # quoted/planning arrival week at KEZAD
OPTS = ["WAIT", "KF"]
# Costs common to all options (excluded from comparison to avoid double counting): emergency freight surcharge, empty-return fee.
COMMON_PER_CONT_USD = 3000 + 1200  # Maersk Hormuz EF 40' dry + Abu Dhabi 40' return fee (cited advisory figures)

# ---------------- Stochastic model (ASSUMED) ----------------
WAIT_DIST = {4: .15, 5: .20, 6: .30, 7: .20, 8: .10, 9: .05}  # 9 = beyond horizon
KF_DIST = {3: .60, 4: .30, 5: .10}
AIR_DIST = {2: .85, 3: .15}
DEMAND_CV = 0.25

def sample(n, seed):
    rng = np.random.default_rng(seed)
    def draw(dist):
        k = np.array(list(dist)); p = np.array(list(dist.values()))
        return rng.choice(k, size=n, p=p)
    sc = dict(WAIT=draw(WAIT_DIST), KF=draw(KF_DIST), AIR=draw(AIR_DIST))  # common (correlated) shock per scenario
    sc["d"] = {s: np.clip(rng.normal(v["d"], DEMAND_CV * v["d"], size=(n, T)), 0, None) for s, v in SKU.items()}
    return sc

# ---------------- Evaluation (exact, vectorised) ----------------
def evaluate(policy, wk, demand):
    """policy: dict(route={k:opt}, air={sku:units}); wk: dict(opt->array of arrival week); demand: sku->(n,T)."""
    n = len(wk["WAIT"])
    fixed = sum(WAIT_COST if o == "WAIT" else KF_COST for o in policy["route"].values())
    air_cost = sum(u * AIR_RATE * SKU[s]["kg"] for s, u in policy["air"].items())
    total = np.full(n, float(fixed + air_cost))
    short_uw = np.zeros(n); served = np.zeros(n); dem_tot = np.zeros(n); hold = np.zeros(n); pen = np.zeros(n)
    per_sku_short = {}
    for s, v in SKU.items():
        inv = np.full(n, float(v["oh"]))
        ssum = np.zeros(n)
        for t in WEEKS:
            arr = np.zeros(n)
            for k, o in policy["route"].items():
                q = CONT[k].get(s, 0)
                if q: arr += q * (wk[o] == t)
            if policy["air"].get(s, 0): arr += policy["air"][s] * (wk["AIR"] == t)
            d = demand[s][:, t - 1]
            avail = np.maximum(inv + arr, 0)
            served += np.minimum(d, avail); dem_tot += d
            inv = inv + arr - d
            hold += v["h"] * np.maximum(inv, 0); pen += v["p"] * np.maximum(-inv, 0)
            ssum += np.maximum(-inv, 0)
        short_uw += ssum; per_sku_short[s] = ssum
    total += hold + pen
    return dict(total=total, spend=fixed + air_cost, short_uw=short_uw, fill=served / dem_tot,
                hold=hold, pen=pen, per_sku_short=per_sku_short)

def det_trajectory(policy):
    wk = {o: np.array([PLAN[o]]) for o in PLAN}
    dem = {s: np.full((1, T), float(v["d"])) for s, v in SKU.items()}
    r = evaluate(policy, wk, dem)
    traj = {}
    for s, v in SKU.items():
        inv = v["oh"]; row = []
        for t in WEEKS:
            arr = sum(CONT[k].get(s, 0) for k, o in policy["route"].items() if PLAN[o] == t)
            if PLAN["AIR"] == t: arr += policy["air"].get(s, 0)
            inv = inv + arr - v["d"]; row.append(round(inv, 2))
        traj[s] = row
    return r, traj

def cvar(x, a=0.95):
    x = np.sort(x); var = np.quantile(x, a)
    return float(x[x >= var].mean()), float(var)

# ---------------- Optimisation ----------------
def solve(scen_wk, scen_dem, objective="mean", alpha=0.90, lexi_service=False):
    """Scenario MIP. objective: 'mean' (risk-neutral SAA) or 'cvar'. One scenario with plan values = deterministic MIP."""
    S = len(scen_wk["WAIT"])
    m = pulp.LpProblem("resp", pulp.LpMinimize)
    y = {(k, o): pulp.LpVariable(f"y_{k}_{o}", cat="Binary") for k in CONT for o in OPTS}
    air = {s: pulp.LpVariable(f"air_{s}", lowBound=0) for s in SKU if SKU[s]["kg"]}
    Ip = {(i, s, t): pulp.LpVariable(f"Ip_{i}_{s}_{t}", lowBound=0) for i in range(S) for s in SKU for t in WEEKS}
    Im = {(i, s, t): pulp.LpVariable(f"Im_{i}_{s}_{t}", lowBound=0) for i in range(S) for s in SKU for t in WEEKS}
    for k in CONT: m += pulp.lpSum(y[k, o] for o in OPTS) == 1
    m += pulp.lpSum(y[k, "KF"] for k in CONT) <= KF_CAP
    m += pulp.lpSum(air[s] * SKU[s]["kg"] for s in air) <= AIR_CAP_KG
    first = pulp.lpSum(y[k, "WAIT"] * WAIT_COST + y[k, "KF"] * KF_COST for k in CONT) + \
            pulp.lpSum(air[s] * AIR_RATE * SKU[s]["kg"] for s in air)
    scost = []
    for i in range(S):
        for s, v in SKU.items():
            prev = v["oh"]
            for t in WEEKS:
                arr = pulp.lpSum(CONT[k].get(s, 0) * y[k, o] for k in CONT for o in OPTS if scen_wk[o][i] == t and CONT[k].get(s, 0))
                if s in air and scen_wk["AIR"][i] == t: arr += air[s]
                m += Ip[i, s, t] - Im[i, s, t] == prev + arr - scen_dem[s][i, t - 1]
                prev = Ip[i, s, t] - Im[i, s, t]
        scost.append(pulp.lpSum(SKU[s]["h"] * Ip[i, s, t] + SKU[s]["p"] * Im[i, s, t] for s in SKU for t in WEEKS))
    if lexi_service:
        short = pulp.lpSum(Im.values()) / S
        m += short
        m.solve(pulp.HiGHS(msg=False)); best = pulp.value(short)
        m += short <= best + 1e-6
        m.setObjective(first + pulp.lpSum(scost) / S)
    elif objective == "mean":
        m.setObjective(first + pulp.lpSum(scost) / S)
    else:  # Rockafellar-Uryasev CVaR linearisation
        eta = pulp.LpVariable("eta"); u = [pulp.LpVariable(f"u_{i}", lowBound=0) for i in range(S)]
        for i in range(S): m += u[i] >= first + scost[i] - eta
        m.setObjective(eta + pulp.lpSum(u) / ((1 - alpha) * S))
    m.solve(pulp.HiGHS(msg=False))
    assert pulp.LpStatus[m.status] == "Optimal", pulp.LpStatus[m.status]
    route = {k: o for k in CONT for o in OPTS if y[k, o].value() > 0.5}
    return dict(route=route, air={s: round(air[s].value(), 2) for s in air}), pulp.value(m.objective)

def plan_scen():
    return {o: np.array([PLAN[o]]) for o in PLAN}, {s: np.full((1, T), float(v["d"])) for s, v in SKU.items()}

if __name__ == "__main__":
    out = {"inputs": dict(WAIT_COST=WAIT_COST, KF_COST=KF_COST, KF_CAP=KF_CAP, AIR_RATE=AIR_RATE, AIR_CAP_KG=AIR_CAP_KG,
                          COMMON_PER_CONT_AED=round(COMMON_PER_CONT_USD * AED_PER_USD), SKU=SKU, CONT=CONT)}
    print("WAIT_COST", WAIT_COST, "KF_COST", KF_COST, "common per cont AED (excluded)", round(COMMON_PER_CONT_USD * AED_PER_USD))
    pols = {}
    pols["P0_fixed_routing"] = dict(route={k: "WAIT" for k in CONT}, air={})
    pols["P1_cost_min_spend"] = dict(route={k: "WAIT" for k in CONT}, air={})  # min spend => cheapest option everywhere
    pols["P2_rule_based"] = dict(route={"K1": "KF", "K2": "WAIT", "K3": "WAIT", "K4": "KF", "K5": "KF"},
                                 air={"A_drill": 200, "C_LED": 300})
    wk1, d1 = plan_scen()
    pols["P3_service_protect"], _ = solve(wk1, d1, lexi_service=True)
    pols["P4_det_MIP"], obj4 = solve(wk1, d1)
    opt = sample(300, seed=7)
    pols["P5_SAA_mean"], obj5 = solve({o: opt[o] for o in PLAN}, opt["d"])
    pols["P6_SAA_CVaR90"], obj6 = solve({o: opt[o] for o in PLAN}, opt["d"], objective="cvar", alpha=0.90)
    print("P4 deterministic objective", round(obj4, 2), "P5 in-sample", round(obj5, 2), "P6 in-sample CVaR90", round(obj6, 2))
    ev = sample(10000, seed=2026)
    ev_ind = None
    rows = {}
    for name, pol in pols.items():
        r_det, traj = det_trajectory(pol)
        r = evaluate(pol, {o: ev[o] for o in PLAN}, ev["d"])
        c95, v95 = cvar(r["total"], 0.95)
        rows[name] = dict(policy=pol, det_total=round(float(r_det["total"][0]), 2), det_short_uw=round(float(r_det["short_uw"][0]), 2),
                          det_hold=round(float(r_det["hold"][0]), 2), det_pen=round(float(r_det["pen"][0]), 2),
                          det_fill=round(float(r_det["fill"][0]), 4), spend=round(r["spend"], 2), traj=traj,
                          mc_mean=round(float(r["total"].mean()), 0), mc_sd=round(float(r["total"].std()), 0),
                          mc_p50=round(float(np.median(r["total"])), 0), mc_VaR95=round(v95, 0), mc_CVaR95=round(c95, 0),
                          mc_short_uw=round(float(r["short_uw"].mean()), 1), mc_fill=round(float(r["fill"].mean()), 4),
                          mc_P_any_short_A=round(float((r["per_sku_short"]["A_drill"] > 0).mean()), 4),
                          mc_se_mean=round(float(r["total"].std() / np.sqrt(len(r["total"]))), 0))
    for name, r in rows.items():
        print("\n==", name, json.dumps(r["policy"]))
        print({k: v for k, v in r.items() if k not in ("policy", "traj")})
        print("det trajectory (end-of-week net inventory):", r["traj"])
    # paired difference vs rule-based (matched seeds)
    base = evaluate(pols["P2_rule_based"], {o: ev[o] for o in PLAN}, ev["d"])["total"]
    for name in pols:
        diff = evaluate(pols[name], {o: ev[o] for o in PLAN}, ev["d"])["total"] - base
        print(f"paired diff {name} - P2: mean {diff.mean():.0f}  95%CI +/- {1.96*diff.std()/np.sqrt(len(diff)):.0f}  P(better than P2) {(diff<0).mean():.3f}")
    # Sensitivity: KF capacity and penalty for A
    print("\nSensitivity (deterministic MIP re-solved):")
    import copy
    for cap in [1, 2, 3, 4, 5]:
        KF_CAP = cap
        globals()["KF_CAP"] = cap
        p, o = solve(wk1, d1)
        print(" KF_CAP", cap, "route", p["route"], "air", p["air"], "obj", round(o, 0))
    globals()["KF_CAP"] = 3
    # Independent (uncorrelated per-container) delays would need per-container draws; reported as structural-uncertainty note.
    # Safety stock examples
    def ss(z, L, sd, d, sL): return z * np.sqrt(L * sd**2 + d**2 * sL**2)
    print("\nSS normal  (z=1.645,L=6,sd=50,d=200,sL=1):", round(ss(1.645, 6, 50, 200, 1), 1))
    print("SS disrupt (z=1.645,L=8,sd=50,d=200,sL=2.5):", round(ss(1.645, 8, 50, 200, 2.5), 1))
    # Robust z example (SYNTHETIC transit counts)
    base_counts = np.array([72, 68, 75, 70, 71, 66, 74, 69, 73, 70, 67, 72, 71, 70])
    med = np.median(base_counts); mad = np.median(np.abs(base_counts - med))
    for x in [64, 52, 38]:
        print(f"robust z for {x}: median {med}, MAD {mad}, z={0.6745*(x-med)/mad:.2f}")
    print("mean/sd baseline", base_counts.mean().round(3), base_counts.std(ddof=1).round(3))
    # CVaR toy
    toy = np.array([10, 12, 11, 13, 10, 14, 12, 11, 40, 60])
    print("toy mean", toy.mean(), "VaR80", np.quantile(toy, .8), "CVaR worst 20% =", np.sort(toy)[-2:].mean())
    json.dump(rows, open("/home/claude/scratch_case/results.json", "w"), indent=1, default=str)
