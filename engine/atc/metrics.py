"""Summary metrics (SIMULATED outputs). Conventions follow research/original/case.py:
VaR95 = np.quantile(x, .95); CVaR95 = mean of x >= VaR95; CI half-width = 1.96 * sd(diff, ddof=0) / sqrt(n);
p_better = share of scenarios where the policy is strictly cheaper than the reference.
"""
from __future__ import annotations

import math

import numpy as np


def cvar(x, a=0.95):
    x = np.sort(np.asarray(x))
    var = np.quantile(x, a)
    return float(x[x >= var].mean()), float(var)


def summarize(res: dict) -> dict:
    tot = res["total"]
    c95, v95 = cvar(tot, 0.95)
    return dict(
        mean=float(tot.mean()), sd=float(tot.std()), p50=float(np.median(tot)), var95=v95, cvar95=c95,
        se_mean=float(tot.std() / math.sqrt(len(tot))),
        fill=float(res["fill"].mean()), fill_by_sku={s: float(v.mean()) for s, v in res["fill_by_sku"].items()},
        short_unit_weeks=float(res["short_uw"].mean()),
        spend=float(res["spend"].mean()), logistics=float(res["logistics"].mean()),
        air_freight=float(res["air_freight"]), acquisition=float(res["acquisition"]),
        p_any_short={s: float((v > 0).mean()) for s, v in res["short_by_sku"].items()},
    )


def paired(a_total, ref_total) -> dict:
    diff = np.asarray(a_total) - np.asarray(ref_total)
    n = len(diff)
    hw = 1.96 * diff.std() / math.sqrt(n)
    return dict(diff_mean=float(diff.mean()), ci95_half=float(hw), ci_low=float(diff.mean() - hw),
                ci_high=float(diff.mean() + hw), p_better=float((diff < 0).mean()))


def rnd_cost(x):
    return None if x is None else int(round(float(x)))


def rnd_rate(x):
    return None if x is None else round(float(x), 4)


def public_summary(m: dict) -> dict:
    """Round a summarize() dict to site conventions (AED whole, rates 4 dp)."""
    return dict(mean=rnd_cost(m["mean"]), sd=rnd_cost(m["sd"]), p50=rnd_cost(m["p50"]), var95=rnd_cost(m["var95"]),
                cvar95=rnd_cost(m["cvar95"]), se_mean=rnd_cost(m["se_mean"]), fill=rnd_rate(m["fill"]),
                fill_by_sku={s: rnd_rate(v) for s, v in m["fill_by_sku"].items()},
                short_unit_weeks=round(m["short_unit_weeks"], 1), spend=rnd_cost(m["spend"]),
                air_freight=rnd_cost(m["air_freight"]), acquisition=rnd_cost(m["acquisition"]),
                p_any_short={s: rnd_rate(v) for s, v in m["p_any_short"].items()})


def public_paired(p: dict) -> dict:
    return dict(diff_mean=rnd_cost(p["diff_mean"]), ci95_half=rnd_cost(p["ci95_half"]),
                ci_low=rnd_cost(p["ci_low"]), ci_high=rnd_cost(p["ci_high"]), p_better=rnd_rate(p["p_better"]))
