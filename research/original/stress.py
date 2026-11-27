"""Stress tests: re-evaluate fixed policies (decided under base assumptions) under shifted distributions. Run: python -I stress.py"""
import sys, json, numpy as np
sys.path.insert(0, "/home/claude/scratch_case")
import case
rows = json.load(open("/home/claude/scratch_case/results.json"))
pols = {k: v["policy"] for k, v in rows.items() if k not in ("P1_cost_min_spend",)}
def run(label):
    ev = case.sample(10000, seed=2026)
    print("\n##", label)
    for n, p in pols.items():
        r = case.evaluate(p, {o: ev[o] for o in case.PLAN}, ev["d"])
        c, _ = case.cvar(r["total"], .95)
        print(f"{n:20s} mean {r['total'].mean():9.0f} CVaR95 {c:9.0f} short_uw {r['short_uw'].mean():7.0f} fill {r['fill'].mean():.3f}")
run("BASE")
case.KF_DIST = {3: .20, 4: .40, 5: .30, 6: .10}   # congestion transfer to east-coast port
run("STRESS1 KF congestion (E[KF]=4.3 wk vs 3.5)")
case.KF_DIST = {3: .60, 4: .30, 5: .10}
case.WAIT_DIST = {6: .2, 7: .3, 8: .3, 9: .2}     # longer closure
run("STRESS2 longer closure (WAIT arrival 6-9+)")
case.WAIT_DIST = {4: .15, 5: .20, 6: .30, 7: .20, 8: .10, 9: .05}
case.DEMAND_CV = 0.5
run("STRESS3 demand CV 0.5")
