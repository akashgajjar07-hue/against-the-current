"""Response to independent review (27 Nov 2026). ALL INPUTS ASSUMED/SIMULATED. Run: python -I review_tests.py
Imports the original case.py unchanged and adds: per-container evaluation (carrier refusal, uncorrelated delays),
integer air, acquisition-cost + terminal-backlog variant, penalty sensitivity, P2+ residual-exposure heuristic,
SAA seed/sample-size convergence, acceptance criteria (iii) per-SKU fill and (iv) 4 stress scenarios."""
import sys, json, copy, math
import numpy as np, pulp
sys.path.insert(0, "/home/claude/scratch_case")
import case
from case import SKU, CONT, OPTS, WEEKS, T, PLAN

BASE = dict(WAIT_DIST=dict(case.WAIT_DIST), KF_DIST=dict(case.KF_DIST), AIR_DIST=dict(case.AIR_DIST), DEMAND_CV=case.DEMAND_CV)
PEN0 = {s: SKU[s]["p"] for s in SKU}
OUT = {}

def reset():
    for k, v in BASE.items(): setattr(case, k, copy.deepcopy(v))
    for s in SKU: SKU[s]["p"] = PEN0[s]

# ---------- per-container scenario generator ----------
def sample_pc(n, seed, correlated=True, accept_p=1.0):
    """Arrival week per container per option. correlated=True reproduces case.sample (one shock per option per scenario)."""
    rng = np.random.default_rng(seed)
    def draw(dist, size):
        k = np.array(list(dist)); p = np.array(list(dist.values())); return rng.choice(k, size=size, p=p)
    if correlated:
        w = draw(case.WAIT_DIST, n); kf = draw(case.KF_DIST, n)
        wk = {c: {"WAIT": w, "KF": kf} for c in CONT}
    else:
        wk = {c: {"WAIT": draw(case.WAIT_DIST, n), "KF": draw(case.KF_DIST, n)} for c in CONT}
    air = draw(case.AIR_DIST, n)
    dem = {s: np.clip(rng.normal(v["d"], case.DEMAND_CV * v["d"], size=(n, T)), 0, None) for s, v in SKU.items()}
    acc = {c: rng.random(n) < accept_p for c in CONT}  # carrier accepts COD request?
    return dict(wk=wk, air=air, d=dem, acc=acc)

def evaluate_pc(pol, sc, acq=False, term_weeks=0):
    n = len(sc["air"])
    total = np.zeros(n); served = np.zeros(n); dem_tot = np.zeros(n)
    per_fill = {}; short_uw = np.zeros(n)
    for c, o in pol["route"].items():
        if o == "WAIT": total += case.WAIT_COST
        else:  # refused COD -> stays on WAIT routing, pays WAIT cost (assume no COD fee charged on refusal)
            total += np.where(sc["acc"][c], case.KF_COST, case.WAIT_COST)
    for s, u in pol["air"].items():
        total += u * case.AIR_RATE * SKU[s]["kg"] + (u * SKU[s]["v"] if acq else 0)
    for s, v in SKU.items():
        inv = np.full(n, float(v["oh"])); sv = np.zeros(n); dt = np.zeros(n)
        for t in WEEKS:
            arr = np.zeros(n)
            for c, o in pol["route"].items():
                q = CONT[c].get(s, 0)
                if not q: continue
                if o == "WAIT": wk = sc["wk"][c]["WAIT"]
                else: wk = np.where(sc["acc"][c], sc["wk"][c]["KF"], sc["wk"][c]["WAIT"])
                arr += q * (wk == t)
            if pol["air"].get(s, 0): arr += pol["air"][s] * (sc["air"] == t)
            d = sc["d"][s][:, t - 1]
            sv += np.minimum(d, np.maximum(inv + arr, 0)); dt += d
            inv = inv + arr - d
            total += v["h"] * np.maximum(inv, 0) + v["p"] * np.maximum(-inv, 0)
            short_uw += np.maximum(-inv, 0)
        total += term_weeks * v["p"] * np.maximum(-inv, 0)  # terminal backlog charged extra weeks
        per_fill[s] = sv / dt; served += sv; dem_tot += dt
    return dict(total=total, fill=served / dem_tot, per_fill=per_fill, short_uw=short_uw)

def cvar(x, a=.95): return case.cvar(x, a)[0]

# ---------- extended solver ----------
def solve2(scen_wk, scen_dem, objective="mean", alpha=0.90, integer_air=False, acq=False, term_weeks=0):
    S = len(scen_wk["WAIT"])
    m = pulp.LpProblem("r", pulp.LpMinimize)
    y = {(k, o): pulp.LpVariable(f"y_{k}_{o}", cat="Binary") for k in CONT for o in OPTS}
    air = {s: pulp.LpVariable(f"a_{s}", lowBound=0, cat="Integer" if integer_air else "Continuous") for s in SKU if SKU[s]["kg"]}
    for k in CONT: m += pulp.lpSum(y[k, o] for o in OPTS) == 1
    m += pulp.lpSum(y[k, "KF"] for k in CONT) <= case.KF_CAP
    m += pulp.lpSum(air[s] * SKU[s]["kg"] for s in air) <= case.AIR_CAP_KG
    first = pulp.lpSum(y[k, "WAIT"] * case.WAIT_COST + y[k, "KF"] * case.KF_COST for k in CONT) + \
        pulp.lpSum(air[s] * (case.AIR_RATE * SKU[s]["kg"] + (SKU[s]["v"] if acq else 0)) for s in air)
    sc = []
    for i in range(S):
        terms = []
        for s, v in SKU.items():
            prev = v["oh"]
            for t in WEEKS:
                Ip = pulp.LpVariable(f"p_{i}_{s}_{t}", lowBound=0); Im = pulp.LpVariable(f"m_{i}_{s}_{t}", lowBound=0)
                arr = pulp.lpSum(CONT[k][s] * y[k, o] for k in CONT for o in OPTS if CONT[k].get(s) and scen_wk[o][i] == t)
                if s in air and scen_wk["AIR"][i] == t: arr += air[s]
                m += Ip - Im == prev + arr - scen_dem[s][i, t - 1]
                prev = Ip - Im
                terms += [v["h"] * Ip, v["p"] * Im * (1 + (term_weeks if t == T else 0))]
        sc.append(pulp.lpSum(terms))
    if objective == "mean": m.setObjective(first + pulp.lpSum(sc) / S)
    else:
        eta = pulp.LpVariable("eta"); u = [pulp.LpVariable(f"u{i}", lowBound=0) for i in range(S)]
        for i in range(S): m += u[i] >= first + sc[i] - eta
        m.setObjective(eta + pulp.lpSum(u) / ((1 - alpha) * S))
    m.solve(pulp.HiGHS(msg=False, timeLimit=300))
    st = pulp.LpStatus[m.status]
    route = {k: o for k in CONT for o in OPTS if y[k, o].value() > 0.5}
    return dict(route=route, air={s: round(air[s].value(), 2) for s in air}), st

def plan(): return {o: np.array([PLAN[o]]) for o in PLAN}, {s: np.full((1, T), float(v["d"])) for s, v in SKU.items()}
def saa_scen(S, seed):
    sc = case.sample(S, seed); return {o: sc[o] for o in PLAN}, sc["d"]

# ---------- P2+ residual-exposure heuristic (spreadsheet-implementable) ----------
def det_short(route, air):
    """Deterministic (plan) penalty-weighted shortage and peak backlog per SKU."""
    pen = 0; peak = {}
    for s, v in SKU.items():
        inv = v["oh"]; pk = 0
        for t in WEEKS:
            arr = sum(CONT[k].get(s, 0) for k, o in route.items() if PLAN[o] == t)
            if PLAN["AIR"] == t: arr += air.get(s, 0)
            inv += arr - v["d"]; pen += v["p"] * max(-inv, 0); pk = max(pk, -inv)
        peak[s] = pk
    return pen, peak

def p2plus():
    route = {k: "WAIT" for k in CONT}
    for _ in range(case.KF_CAP):  # 1) divert one container at a time, recomputing residual exposure after each
        base, _ = det_short(route, {})
        best = None
        for k in CONT:
            if route[k] == "KF": continue
            r2 = dict(route); r2[k] = "KF"
            gain = base - det_short(r2, {})[0] - (case.KF_COST - case.WAIT_COST)
            if best is None or gain > best[0]: best = (gain, k)
        if best is None or best[0] <= 0: break
        route[best[1]] = "KF"
    # 2) only then air-freight the RESIDUAL peak backlog, highest penalty-per-kg first, capped by allotment
    _, peak = det_short(route, {})
    air = {}; kg_left = case.AIR_CAP_KG
    for s in sorted([s for s in SKU if SKU[s]["kg"]], key=lambda s: -SKU[s]["p"] / SKU[s]["kg"]):
        u = min(math.ceil(peak[s]), int(kg_left // SKU[s]["kg"]))
        if u > 0 and SKU[s]["p"] * 1 > case.AIR_RATE * SKU[s]["kg"] / 6:  # buy only if ~6 wk of penalty covers freight (rule of thumb, ASSUMED)
            air[s] = u; kg_left -= u * SKU[s]["kg"]
    return dict(route=route, air=air)

R = json.load(open("/home/claude/scratch_case/results.json"))
P = {k: v["policy"] for k, v in R.items() if k not in ("P1_cost_min_spend",)}

def table(pols, sc, ref="P2_rule_based", **kw):
    res = {n: evaluate_pc(p, sc, **kw) for n, p in pols.items()}
    rows = {}
    for n, r in res.items():
        diff = r["total"] - res[ref]["total"]
        rows[n] = dict(mean=round(float(r["total"].mean())), cvar95=round(cvar(r["total"])), fill=round(float(r["fill"].mean()), 4),
                       fill_A=round(float(r["per_fill"]["A_drill"].mean()), 4), fill_B=round(float(r["per_fill"]["B_adhes"].mean()), 4),
                       fill_C=round(float(r["per_fill"]["C_LED"].mean()), 4),
                       d_vs_ref=round(float(diff.mean())), ci=round(float(1.96 * diff.std() / np.sqrt(len(diff)))), p_better=round(float((diff < 0).mean()), 3))
    return rows

def show(title, rows):
    print("\n##", title)
    for n, r in rows.items(): print(f"  {n:22s}", r)

if __name__ == "__main__":
    reset()
    # 0) reproduction check: per-container evaluator with correlated shocks must match case.evaluate on the same seed
    ev_old = case.sample(10000, 2026)
    r_old = case.evaluate(P["P5_SAA_mean"], {o: ev_old[o] for o in PLAN}, ev_old["d"])["total"].mean()
    print("Reproduction: original P5 mean (results.json)", R["P5_SAA_mean"]["mc_mean"], "re-run", round(float(r_old)))

    # 1) P2+ and integer air
    P["P2plus_residual"] = p2plus()
    wk1, d1 = plan()
    P["P4i_det_MIP_int"], s4 = solve2(wk1, d1, integer_air=True)
    w, d = saa_scen(300, 7)
    P["P5i_SAA_int"], s5 = solve2(w, d, integer_air=True)
    P["P6i_CVaR_int"], s6 = solve2(w, d, objective="cvar", integer_air=True)
    print("status", s4, s5, s6)
    for n in ["P2plus_residual", "P4i_det_MIP_int", "P5i_SAA_int", "P6i_CVaR_int"]: print(" ", n, P[n])
    OUT["policies"] = P

    sc = sample_pc(10000, 2026)
    OUT["base"] = table(P, sc); show("BASE (correlated, all CODs accepted)", OUT["base"])
    OUT["base_vs_P2plus"] = table(P, sc, ref="P2plus_residual"); show("BASE, paired vs P2+", {k: OUT["base_vs_P2plus"][k] for k in ["P5_SAA_mean", "P5i_SAA_int", "P6i_CVaR_int", "P4i_det_MIP_int"]})

    # 2) Stress scenarios (4 pre-registered-style + extras); policies FIXED as decided under base assumptions
    stresses = {}
    case.KF_DIST = {3: .20, 4: .40, 5: .30, 6: .10}; stresses["S1_KF_congestion"] = table(P, sample_pc(10000, 2026)); reset()
    case.WAIT_DIST = {6: .2, 7: .3, 8: .3, 9: .2}; stresses["S2_longer_closure"] = table(P, sample_pc(10000, 2026)); reset()
    case.DEMAND_CV = 0.5; stresses["S3_demand_CV0.5"] = table(P, sample_pc(10000, 2026)); reset()
    stresses["S4_carrier_refusal_30pct"] = table(P, sample_pc(10000, 2026, accept_p=0.7))
    stresses["S5_uncorrelated_delays"] = table(P, sample_pc(10000, 2026, correlated=False))
    stresses["S6_terminal_backlog_2wk"] = table(P, sc, term_weeks=2)
    stresses["S7_acquisition_cost_included"] = table(P, sc, acq=True)
    for k, v in stresses.items(): show(k, v)
    OUT["stress"] = stresses

    # 3) Acceptance criteria for P5 (as published) and P5i vs P2 and vs P2+
    def accept(name, ref, base, sts):
        b = base[name]; r = base[ref]
        i = b["d_vs_ref"] < 0 and b["d_vs_ref"] + b["ci"] < 0
        ii = b["cvar95"] <= 1.05 * r["cvar95"]
        iii = all(b[f] >= r[f] - 0.05 for f in ["fill_A", "fill_B", "fill_C"])
        holds = []
        for k in ["S1_KF_congestion", "S2_longer_closure", "S3_demand_CV0.5", "S4_carrier_refusal_30pct"]:
            x = sts[k][name]; y = sts[k][ref]
            holds.append(bool(x["d_vs_ref"] + x["ci"] < 0 and x["cvar95"] <= 1.05 * y["cvar95"]) if ref == "P2_rule_based" else None)
        return dict(i=bool(i), ii=bool(ii), iii=bool(iii), iv_holds=holds)
    OUT["acceptance_P5_vs_P2"] = accept("P5_SAA_mean", "P2_rule_based", OUT["base"], stresses)
    OUT["acceptance_P5i_vs_P2"] = accept("P5i_SAA_int", "P2_rule_based", OUT["base"], stresses)
    OUT["acceptance_P6i_vs_P2"] = accept("P6i_CVaR_int", "P2_rule_based", OUT["base"], stresses)
    print("\nAcceptance:", json.dumps({k: OUT[k] for k in OUT if k.startswith("acceptance")}, indent=0))

    # 4) Penalty sensitivity: scale penalties, re-solve P5i (S=300 seed 7) and P2+, evaluate on matched scenarios with SAME penalties
    sens = {}
    for label, mult in [("x0.25", {s: .25 for s in SKU}), ("x0.5", {s: .5 for s in SKU}), ("x1", {s: 1 for s in SKU}),
                        ("x2", {s: 2 for s in SKU}), ("A_x0.5", {"A_drill": .5, "B_adhes": 1, "C_LED": 1}),
                        ("B_x3", {"A_drill": 1, "B_adhes": 3, "C_LED": 1})]:
        for s in SKU: SKU[s]["p"] = PEN0[s] * mult[s]
        w, d = saa_scen(300, 7)
        p5, _ = solve2(w, d, integer_air=True)
        p2p = p2plus()
        rows = table({"P2_rule_based": P["P2_rule_based"], "P2plus": p2p, "P5i": p5}, sc)
        sens[label] = dict(P5i=p5, P2plus=p2p, P5i_vs_P2=rows["P5i"]["d_vs_ref"], P5i_mean=rows["P5i"]["mean"],
                           P2_mean=rows["P2_rule_based"]["mean"], P2plus_mean=rows["P2plus"]["mean"])
        print("sens", label, sens[label])
        reset()
    OUT["penalty_sensitivity"] = sens

    # 5) Acquisition cost + terminal backlog inside the optimisation
    w, d = saa_scen(300, 7)
    p5a, _ = solve2(w, d, integer_air=True, acq=True, term_weeks=2)
    rows = table({"P2_rule_based": P["P2_rule_based"], "P2plus": P["P2plus_residual"], "P5i": P["P5i_SAA_int"], "P5i_acq_term": p5a}, sc, acq=True, term_weeks=2)
    OUT["acq_terminal"] = dict(policy=p5a, rows=rows); show("Acquisition + terminal backlog in objective and evaluation " + json.dumps(p5a), rows)

    # 6) SAA convergence: seeds x sample sizes, out-of-sample mean on common eval set
    conv = []
    for S in [50, 150, 300]:
        for seed in range(1, 9):
            w, d = saa_scen(S, 100 + seed)
            p, _ = solve2(w, d, integer_air=True)
            r = evaluate_pc(p, sc)["total"]
            conv.append(dict(S=S, seed=100 + seed, route="".join("K" if p["route"][k] == "KF" else "." for k in CONT), air=p["air"], oos_mean=round(float(r.mean()))))
            print("conv", conv[-1])
    OUT["saa_convergence"] = conv
    json.dump(OUT, open("/home/claude/scratch_case/review_results.json", "w"), indent=1, default=str)
    print("saved")
