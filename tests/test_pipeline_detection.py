"""Detection tests on a SYNTHETIC series (never written to site/)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from test_pipeline_fixtures import RED_SEA_INJECT, synthetic_daily

from pipeline import constants as C
from pipeline import detection as D

END = "2024-12-31"


def series_with_drop():
    return synthetic_daily(60, "2019-01-01", END, seed=7, shocks=[(RED_SEA_INJECT, 0.4)])


def test_finds_injected_drop_shortly_after_onset():
    a = D.analyse_series(series_with_drop())
    ep = D.match_event(a["episodes"], RED_SEA_INJECT, (-14, 120), "drop")
    assert ep is not None
    delay = (pd.Timestamp(ep.detection) - pd.Timestamp(RED_SEA_INJECT)).days
    assert 0 <= delay <= 14
    # nothing fires before the injected break in the out-of-sample validation window
    fa = D.false_alarm_rate([e for e in a["episodes"] if e.direction == "drop"], C.VALIDATION_START, "2023-11-19")
    assert fa["episodes"] == 0


def test_one_episode_not_many_confirmations():
    a = D.analyse_series(series_with_drop())
    drops = [e for e in a["episodes"] if e.direction == "drop" and e.detection >= RED_SEA_INJECT]
    assert len(drops) == 1           # a long drop is one episode
    assert drops[0].days_beyond > 100


def test_causality_future_data_does_not_change_past():
    s = series_with_drop()
    cut = pd.Timestamp("2023-12-15")
    full = D.analyse_series(s)
    trunc = D.analyse_series(s[s.index <= cut])
    pd.testing.assert_series_equal(full["z"][full["z"].index <= cut], trunc["z"], check_names=False)
    # perturb the future wildly: z up to the cut is unchanged
    s2 = s.copy()
    s2[s2.index > cut] = 10_000
    pert = D.analyse_series(s2)
    pd.testing.assert_series_equal(full["z"][full["z"].index <= cut], pert["z"][pert["z"].index <= cut], check_names=False)
    # detection dates up to the cut agree
    f_det = [e.detection for e in full["episodes"] if e.detection <= cut.strftime("%Y-%m-%d")]
    t_det = [e.detection for e in trunc["episodes"]]
    assert f_det == t_det


def test_trailing_mean_is_right_aligned():
    s = pd.Series(np.arange(10, dtype=float), index=pd.date_range("2020-01-01", periods=10))
    m = D.trailing_mean(s)
    assert np.isnan(m.iloc[3])            # fewer than 5 observations
    assert m.iloc[6] == np.mean(np.arange(7))  # days 0..6 only, no future


def test_missing_is_not_zero():
    s = synthetic_daily(60, "2019-01-01", END, seed=3)
    gap = (s.index >= "2023-06-01") & (s.index <= "2023-06-30")
    s_missing = s.copy()
    s_missing[gap] = np.nan
    s_zero = s.copy()
    s_zero[gap] = 0.0
    eps_missing = [e for e in D.analyse_series(s_missing)["episodes"] if "2023-06-01" <= e.detection <= "2023-07-10"]
    eps_zero = [e for e in D.analyse_series(s_zero)["episodes"] if "2023-06-01" <= e.detection <= "2023-07-10"]
    assert eps_missing == []
    assert any(e.direction == "drop" for e in eps_zero)


def test_missing_day_resets_unconfirmed_run():
    idx = pd.date_range("2024-01-01", periods=6)
    z = pd.Series([-4.0, -4.0, np.nan, -4.0, -4.0, 0.0], index=idx)
    assert D.find_episodes(z, "drop") == []
    z2 = pd.Series([-4.0, -4.0, -4.0, np.nan, -4.0, 0.0], index=idx)
    eps = D.find_episodes(z2, "drop")
    assert len(eps) == 1 and eps[0].detection == "2024-01-03" and eps[0].end == "2024-01-05"


def test_mad_zero_guard():
    s = pd.Series(5.0, index=pd.date_range("2019-01-01", END))
    a = D.analyse_series(s)
    z = a["z"].dropna()
    assert np.isfinite(z).all() and (z == 0).all()
    assert a["episodes"] == []
    s2 = s.copy()
    s2[s2.index >= "2024-03-01"] = 0.0
    eps = D.analyse_series(s2)["episodes"]
    assert any(e.direction == "drop" and e.detection.startswith("2024-03") for e in eps)


def test_surge_direction():
    s = synthetic_daily(80, "2019-01-01", END, seed=11, shocks=[(RED_SEA_INJECT, 1.6)])
    a = D.analyse_series(s)
    ep = D.match_event(a["episodes"], RED_SEA_INJECT, (-14, 120))
    assert ep is not None and ep.direction == "surge"


def test_pelt_finds_break_near_injection():
    out = D.pelt_changepoints(series_with_drop())
    bk = [pd.Timestamp(d) for d in out["by_multiplier"]["1.0"]]
    assert any(abs((b - pd.Timestamp(RED_SEA_INJECT)).days) <= 14 for b in bk)
    assert set(out["by_multiplier"]) == {str(m) for m in C.PELT_PENALTY_SENSITIVITY}
