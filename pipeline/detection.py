"""Detection layer: causal robust z alerts + retrospective PELT change points.

Pure functions on pandas Series; no I/O. All thresholds come from constants.

Definitions
-----------
* daily series: one value per calendar day; days absent from the snapshot are NaN
  (missing is never zero).
* smoothed s_t: trailing (causal) 7-day mean, needs >= 5 observed days in the window.
* seasonal baseline: for each day-of-year d, the median and MAD of the *smoothed*
  series over the calibration window (2019-01-01..2022-12-31, 2020 Q2 excluded),
  pooling calendar days within +/-14 days of d. It is fixed once computed, so for
  any date after the calibration window the z-score only uses past data.
  Dates inside the calibration window are flagged in_sample.
* robust z_t = (s_t - median_d) / max(1.4826 * MAD_d, 1.0, 0.05 * |median_d|)
  (the max() is the MAD == 0 guard).
* alert episode: >= 3 consecutive *observed* days with z beyond the threshold.
  A missing day resets an unconfirmed run. After confirmation the episode lasts until
  the first observed day back inside the threshold. One episode = one alert, however
  long it lasts (days 4, 5, ... are not extra confirmations).
* PELT (ruptures) on weekly means: retrospective labelling only, never ground truth.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, asdict

import numpy as np
import pandas as pd

from . import constants as C


# ---------------------------------------------------------------- series prep
def to_daily(dates: pd.Series, values: pd.Series, start: str, end: str | pd.Timestamp) -> pd.Series:
    """Place observations on a full daily calendar; absent days are NaN."""
    s = pd.Series(pd.to_numeric(values).to_numpy(dtype=float), index=pd.DatetimeIndex(dates))
    if s.index.has_duplicates:
        raise ValueError("duplicate dates in series")
    idx = pd.date_range(pd.Timestamp(start), pd.Timestamp(end), freq="D")
    return s.reindex(idx)  # NO fillna: missing stays missing


def trailing_mean(s: pd.Series, window: int = C.SMOOTH_WINDOW, min_periods: int = C.SMOOTH_MIN_PERIODS) -> pd.Series:
    """Right-aligned (causal) rolling mean over calendar days."""
    return s.rolling(window=window, min_periods=min_periods).mean()


def doy365(idx: pd.DatetimeIndex) -> np.ndarray:
    """Day of year on a 365-day calendar (29 Feb shares 60 with 1 Mar)."""
    d = idx.day_of_year.to_numpy().copy()
    leap_after_feb = idx.is_leap_year & (idx.month > 2)
    d[leap_after_feb] -= 1
    return d


def calibration_mask(idx: pd.DatetimeIndex, start: str = C.CALIBRATION_START, end: str = C.CALIBRATION_END,
                     exclude=C.CALIBRATION_EXCLUDE) -> np.ndarray:
    m = (idx >= pd.Timestamp(start)) & (idx <= pd.Timestamp(end))
    for a, b in exclude:
        m &= ~((idx >= pd.Timestamp(a)) & (idx <= pd.Timestamp(b)))
    return np.asarray(m)


def seasonal_baseline(smoothed: pd.Series, half_window: int = C.SEASONAL_HALF_WINDOW,
                      min_obs: int = C.SEASONAL_MIN_OBS, **cal_kw) -> pd.DataFrame:
    """Median / MAD / n per day-of-year (1..365) from calibration-window smoothed values."""
    m = calibration_mask(smoothed.index, **cal_kw)
    cal = smoothed[m]
    cal = cal[cal.notna()]
    cal_doy = doy365(cal.index)
    vals = cal.to_numpy()
    rows = []
    for d in range(1, 366):
        dist = np.abs(cal_doy - d)
        dist = np.minimum(dist, 365 - dist)
        v = vals[dist <= half_window]
        if len(v) >= min_obs:
            med = float(np.median(v))
            mad = float(np.median(np.abs(v - med)))
        else:
            med = mad = float("nan")
        rows.append((d, med, mad, len(v)))
    return pd.DataFrame(rows, columns=["doy", "median", "mad", "n"]).set_index("doy")


def robust_scale(median: np.ndarray, mad: np.ndarray) -> np.ndarray:
    return np.maximum.reduce([C.MAD_TO_SIGMA * mad,
                              np.full_like(mad, C.SCALE_FLOOR_ABS),
                              C.SCALE_FLOOR_REL * np.abs(median)])


def robust_z(smoothed: pd.Series, baseline: pd.DataFrame) -> pd.Series:
    d = doy365(smoothed.index)
    med = baseline["median"].reindex(d).to_numpy()
    mad = baseline["mad"].reindex(d).to_numpy()
    scale = robust_scale(med, mad)
    z = (smoothed.to_numpy() - med) / scale
    return pd.Series(z, index=smoothed.index)  # NaN wherever smoothed or baseline is NaN


# ---------------------------------------------------------------- episodes
@dataclass
class Episode:
    direction: str
    run_start: str        # first day of the qualifying run
    detection: str        # day the rule is satisfied (k-th consecutive observed day)
    end: str              # last observed day beyond threshold
    days_beyond: int
    extreme_z: float
    in_sample: bool       # detection date inside the calibration window

    def to_dict(self) -> dict:
        d = asdict(self)
        d["extreme_z"] = round(self.extreme_z, 2)
        return d


def find_episodes(z: pd.Series, direction: str, threshold: float = C.Z_THRESHOLD,
                  k: int = C.CONSECUTIVE_DAYS) -> list[Episode]:
    if direction not in ("drop", "surge"):
        raise ValueError(direction)
    cal_end = pd.Timestamp(C.CALIBRATION_END)
    cal_start = pd.Timestamp(C.CALIBRATION_START)
    eps: list[Episode] = []
    run: list[tuple[pd.Timestamp, float]] = []
    active: Episode | None = None
    for t, v in z.items():
        if v is None or (isinstance(v, float) and math.isnan(v)):
            if active is None:
                run = []          # missing resets an unconfirmed run
            continue              # missing does not end a confirmed episode
        beyond = v <= -threshold if direction == "drop" else v >= threshold
        if active is not None:
            if beyond:
                active.end = t.strftime("%Y-%m-%d")
                active.days_beyond += 1
                active.extreme_z = min(active.extreme_z, v) if direction == "drop" else max(active.extreme_z, v)
            else:
                eps.append(active)
                active = None
                run = []
            continue
        if beyond:
            run.append((t, v))
            if len(run) >= k:
                zs = [x[1] for x in run]
                active = Episode(
                    direction=direction,
                    run_start=run[0][0].strftime("%Y-%m-%d"),
                    detection=t.strftime("%Y-%m-%d"),
                    end=t.strftime("%Y-%m-%d"),
                    days_beyond=len(run),
                    extreme_z=min(zs) if direction == "drop" else max(zs),
                    in_sample=bool(cal_start <= t <= cal_end),
                )
        else:
            run = []
    if active is not None:
        eps.append(active)
    return eps


# ---------------------------------------------------------------- PELT
def weekly_means(s: pd.Series, min_days: int = 4) -> pd.Series:
    """Non-overlapping weekly means (weeks ending Sunday); weeks with < min_days observed are dropped."""
    g = s.resample("W-SUN")
    m = g.mean()
    n = g.count()
    return m[n >= min_days]


def deseasonalise(s_daily: pd.Series, baseline: pd.DataFrame) -> pd.Series:
    """Daily value / calibration seasonal median for that day-of-year (1.0 = seasonal normal).
    Denominator floored at SCALE_FLOOR_ABS so tiny or zero medians cannot explode the ratio."""
    med = baseline["median"].reindex(doy365(s_daily.index)).to_numpy()
    den = np.where(np.isnan(med), np.nan, np.maximum(med, C.SCALE_FLOOR_ABS))
    return pd.Series(s_daily.to_numpy() / den, index=s_daily.index)


def pelt_changepoints(s_daily: pd.Series, baseline: pd.DataFrame | None = None, beta: float = C.PELT_PENALTY_BETA,
                      multipliers=C.PELT_PENALTY_SENSITIVITY) -> dict:
    """Retrospective change points on weekly means of the deseasonalised series (value /
    seasonal median) when a baseline is given, else of the raw series. Returns breakpoint
    week-end dates for each penalty multiplier, plus segment means for multiplier 1.0."""
    import ruptures as rpt

    if baseline is None:
        baseline = seasonal_baseline(trailing_mean(s_daily))
    raw_w = weekly_means(s_daily)
    w = weekly_means(deseasonalise(s_daily, baseline))
    w = w[w.notna()]
    n = len(w)
    out = {"model": C.PELT_MODEL, "min_size_weeks": C.PELT_MIN_SIZE_WEEKS, "n_weeks": n,
           "series": "weekly mean of daily value / calibration seasonal median (1.0 = seasonal normal)",
           "penalty_formula": f"{beta} * log(n) on weekly series / sigma_noise "
                              "(sigma_noise = 1.4826 * MAD(diff) / sqrt(2))",
           "by_multiplier": {}, "segments": []}
    if n < 3 * C.PELT_MIN_SIZE_WEEKS:
        out["note"] = "too few weeks for PELT"
        return out
    y = w.to_numpy(dtype=float)
    diffs = np.diff(y)
    sigma = C.MAD_TO_SIGMA * float(np.median(np.abs(diffs - np.median(diffs)))) / math.sqrt(2)
    if not np.isfinite(sigma) or sigma <= 0:
        sigma = float(np.std(y)) or 1.0
    ys = (y / sigma).reshape(-1, 1)
    base_pen = beta * math.log(n)
    algo = rpt.Pelt(model=C.PELT_MODEL, min_size=C.PELT_MIN_SIZE_WEEKS, jump=C.PELT_JUMP).fit(ys)
    for mult in multipliers:
        bkps = algo.predict(pen=base_pen * mult)
        dates = [w.index[b - 1].strftime("%Y-%m-%d") for b in bkps[:-1]]  # week-end of last week in segment
        out["by_multiplier"][str(mult)] = dates
        if mult == 1.0:
            start = 0
            for b in bkps:
                seg = y[start:b]
                raw_seg = raw_w.reindex(w.index[start:b])
                out["segments"].append({
                    "from_week_ending": w.index[start].strftime("%Y-%m-%d"),
                    "to_week_ending": w.index[b - 1].strftime("%Y-%m-%d"),
                    "mean_relative_to_seasonal_normal": round(float(np.mean(seg)), 3),
                    "mean_daily_value": round(float(np.nanmean(raw_seg.to_numpy())), 2),
                })
                start = b
    out["sigma_noise"] = round(sigma, 4)
    out["penalty"] = round(base_pen, 4)
    return out


# ---------------------------------------------------------------- scoring
def match_event(episodes: list[Episode], event_date: str, window=(-14, 120), direction: str | None = None) -> Episode | None:
    ev = pd.Timestamp(event_date)
    lo, hi = ev + pd.Timedelta(days=window[0]), ev + pd.Timedelta(days=window[1])
    cands = [e for e in episodes if lo <= pd.Timestamp(e.detection) <= hi and (direction is None or e.direction == direction)]
    return min(cands, key=lambda e: e.detection) if cands else None


def false_alarm_rate(episodes: list[Episode], start: str, end: str) -> dict:
    a, b = pd.Timestamp(start), pd.Timestamp(end)
    hits = [e for e in episodes if a <= pd.Timestamp(e.detection) <= b]
    years = ((b - a).days + 1) / 365.25
    return {"window": [start, end], "episodes": len(hits),
            "per_year": round(len(hits) / years, 2) if years > 0 else None,
            "detections": [e.detection for e in hits]}


def analyse_series(daily: pd.Series) -> dict:
    """Full detection pipeline for one daily series (NaN = missing)."""
    smoothed = trailing_mean(daily)
    base = seasonal_baseline(smoothed)
    z = robust_z(smoothed, base)
    episodes = []
    for d in C.DIRECTIONS:
        episodes.extend(find_episodes(z, d))
    episodes.sort(key=lambda e: e.detection)
    return {"smoothed": smoothed, "baseline": base, "z": z, "episodes": episodes,
            "baseline_days_available": int(base["median"].notna().sum())}
