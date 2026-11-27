"""Build site/data/signal/*.json from the latest *validated* PortWatch snapshot.

If no validated snapshot exists, every signal file is written with "data": null and
meta.status "NOT_FETCHED" (no snapshot) or "VALIDATION_FAILED" (snapshot exists but
failed validation). The site must then render a NO DATA state.

Output encoding (deviation from the row-object sketch in CONTRACTS section 5, made
to stay under the 500 KB budget): each file carries one shared daily calendar
`data.dates` and per-series column arrays aligned to it; null = no observation that
day (never zero-filled).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from . import constants as C
from . import detection as D
from .common import EVIDENCE_SRC_DIR, SIGNAL_OUT, SNAPSHOT_DIR, envelope, read_json, rel, write_json
from .snapshot import latest_snapshot, latest_validated, load_layer, snapshot_date, typed
from .validate import check_no_zero_fill

GENERATOR = "pipeline/build_signal.py"
SOURCE = "International Monetary Fund, PortWatch (https://portwatch.imf.org), Daily_Chokepoints_Data / Daily_Ports_Data (ArcGIS FeatureServer)"

CHOKEPOINT_OUT = {  # output name -> snapshot column
    "n_total": "n_total",
    "n_container": "n_container",
    "n_tanker": "n_tanker",
    "capacity_total": "capacity",
}
CHOKEPOINT_MA7 = ["n_total", "n_container"]
PORT_OUT = {
    "portcalls": "portcalls",
    "portcalls_container": "portcalls_container",
    "import": "import",
    "export": "export",
}
PORT_MA7 = ["portcalls", "portcalls_container"]  # tonnage ma7 omitted for the 500 KB budget
MA7_DECIMALS = {"n_total": 1, "n_container": 1, "portcalls": 1, "portcalls_container": 1, "import": 0, "export": 0}

AVAILABILITY_NOTE = (
    "availability = snapshot fetch date: historical publication dates of each PortWatch "
    "observation are not known, so true historical availability is not established. PortWatch "
    "states weekly updates (Tuesdays 9 AM ET), so an observation was plausibly available within "
    "~1-2 weeks, but this is NOT used. Detection is therefore labelled retrospective."
)


def _num(v, decimals: int | None = None):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return None
    if decimals is None:
        return int(round(float(v)))
    if decimals == 0:
        return int(round(float(v)))
    return round(float(v), decimals)


def _status_files(status: str, reason: str, out_dir: Path) -> None:
    for fid, prov in (("chokepoints_daily", "REAL"), ("ports_daily", "REAL"),
                      ("freshness", "REAL"), ("detection", "DERIVED")):
        write_json(out_dir / f"{fid}.json", envelope(
            fid, prov, GENERATOR, SOURCE, None,
            notes=[reason, "The site must show a NO DATA state. No values are invented or carried over."],
            status=status))


def _calendar(df: pd.DataFrame, since: str) -> pd.DatetimeIndex:
    return pd.date_range(pd.Timestamp(since), df["date"].max(), freq="D")


def _series_columns(df: pd.DataFrame, pid: str, cal: pd.DatetimeIndex, out_map: dict, ma_fields: list[str]) -> tuple[dict, dict, dict]:
    sub = df[df["portid"] == pid].sort_values("date")
    values, ma7, dailies = {}, {}, {}
    for out_name, col in out_map.items():
        daily = D.to_daily(sub["date"], sub[col], cal[0], cal[-1])
        dailies[out_name] = daily
        values[out_name] = [_num(v) for v in daily.to_numpy()]
        if out_name in ma_fields:
            m = D.trailing_mean(daily)
            ma7[out_name] = [_num(v, MA7_DECIMALS[out_name]) for v in m.to_numpy()]
    return values, ma7, dailies


def build_daily_file(df: pd.DataFrame, layer_key: str, since: str, out_map: dict, ma_fields: list[str]) -> tuple[dict, dict]:
    ids = C.LAYERS[layer_key]["ids"]
    cal = _calendar(df, since)
    dates = [d.strftime("%Y-%m-%d") for d in cal]
    series, primaries, problems = [], {}, []
    for pid, name in ids.items():
        values, ma7, dailies = _series_columns(df, pid, cal, out_map, ma_fields)
        primary_out = C.LAYERS[layer_key]["primary"] if layer_key == "ports" else "n_total"
        primaries[pid] = dailies[primary_out]
        problems += check_no_zero_fill(df, dates, values[primary_out], pid)
        obs = int(sum(v is not None for v in values[primary_out]))
        series.append({"portid": pid, "name": name, "observed_days": obs,
                       "missing_days": len(dates) - obs, "values": values, "ma7": ma7})
    if problems:
        raise RuntimeError("zero-fill guard failed: " + "; ".join(problems[:5]))
    data = {
        "dates": dates,
        "fields": list(out_map),
        "ma7_fields": ma_fields,
        "ma7_definition": f"trailing {C.SMOOTH_WINDOW}-day mean ending on the date; null if fewer than "
                          f"{C.SMOOTH_MIN_PERIODS} of the {C.SMOOTH_WINDOW} days are observed",
        "series": series,
    }
    return data, primaries


def _load_events() -> dict:
    with open(EVIDENCE_SRC_DIR / "events.yaml", encoding="utf-8") as fh:
        evs = yaml.safe_load(fh)["events"]
    return {e["id"]: e for e in evs}


def build_detection(primaries: dict[str, pd.Series], names: dict[str, str], snap_date: str) -> dict:
    events = _load_events()
    per_series = {}
    analyses = {}
    z_dates = None
    for pid, daily in primaries.items():
        a = D.analyse_series(daily)
        analyses[pid] = a
        pelt = D.pelt_changepoints(daily, a["baseline"])
        if z_dates is None or len(a["z"]) > len(z_dates):
            z_dates = a["z"].index
        alerts = []
        for ep in a["episodes"]:
            alerts.append({
                **ep.to_dict(),
                "five_dates": {
                    "event": None,
                    "observation": ep.detection,
                    "availability": snap_date,
                    "detection": ep.detection,
                    "decision": None,
                },
                "matched_event_id": None,
            })
        per_series[pid] = {
            "portid": pid,
            "name": names[pid],
            "field": "n_total" if pid.startswith("chokepoint") else "portcalls",
            "baseline_days_available": a["baseline_days_available"],
            "z_start": a["z"].index[0].strftime("%Y-%m-%d"),
            "z": [_num(v, 2) for v in a["z"].to_numpy()],
            "alerts": alerts,
            "false_alarms_validation": D.false_alarm_rate(
                [e for e in a["episodes"]], C.VALIDATION_START, C.VALIDATION_END),
            "alerts_in_calibration_in_sample": sum(e.in_sample for e in a["episodes"]),
            "pelt": pelt,
        }

    holdouts = []
    for h in C.HOLDOUTS:
        ev = events[h["event_id"]]
        ev_date = str(ev["date"])
        res = {"id": h["id"], "label": h["label"], "scoring": h["scoring"],
               "event": {"id": ev["id"], "date": ev_date, "title": ev["title"],
                         "source_url": ev["source_url"], "confidence": ev["confidence"]},
               "match_window_days": h["match_window_days"], "series": []}
        for pid in [h["primary_series"]] + h["secondary_series"]:
            if pid not in analyses:
                continue
            want_dir = "drop" if pid == h["primary_series"] else None
            ep = D.match_event(analyses[pid]["episodes"], ev_date, tuple(h["match_window_days"]), want_dir)
            entry = {"portid": pid, "role": "primary" if pid == h["primary_series"] else "secondary",
                     "detected": ep is not None}
            if ep is not None:
                delay = (pd.Timestamp(ep.detection) - pd.Timestamp(ev_date)).days
                entry.update({
                    "direction": ep.direction,
                    "detection_delay_days": delay,
                    "five_dates": {"event": ev_date, "observation": ep.detection, "availability": snap_date,
                                   "detection": ep.detection, "decision": None},
                    "episode": ep.to_dict(),
                })
                for al in per_series[pid]["alerts"]:
                    if al["detection"] == ep.detection and al["direction"] == ep.direction:
                        al["matched_event_id"] = ev["id"]
                        al["five_dates"]["event"] = ev_date
            res["series"].append(entry)
        holdouts.append(res)

    return {
        "label": "retrospective disruption detection",
        "z_dates_start": per_series[next(iter(per_series))]["z_start"] if per_series else None,
        "series": list(per_series.values()),
        "holdouts": holdouts,
        "method": {
            "smoothing": f"trailing {C.SMOOTH_WINDOW}-day mean (causal), min {C.SMOOTH_MIN_PERIODS} observed days",
            "baseline": (f"seasonal median/MAD of the smoothed series by day-of-year (+/-{C.SEASONAL_HALF_WINDOW} days) "
                         f"over {C.CALIBRATION_START}..{C.CALIBRATION_END}, excluding {C.CALIBRATION_EXCLUDE}; "
                         f"fixed after calibration, so z after {C.CALIBRATION_END} uses only past data"),
            "robust_z": (f"(s - median) / max({C.MAD_TO_SIGMA}*MAD, {C.SCALE_FLOOR_ABS}, {C.SCALE_FLOOR_REL}*|median|)"
                         " - the max() is the MAD==0 guard"),
            "alert_rule": (f"|z| >= {C.Z_THRESHOLD} for {C.CONSECUTIVE_DAYS} consecutive observed days; "
                           "reported as ONE episode (not one confirmation per day); missing days reset an "
                           "unconfirmed run and never count as zero"),
            "directions": list(C.DIRECTIONS),
            "in_sample": "alerts with detection inside the calibration window are in-sample (baseline saw those days)",
            "validation_window": [C.VALIDATION_START, C.VALIDATION_END],
            "pelt": (f"ruptures PELT model={C.PELT_MODEL}, min_size={C.PELT_MIN_SIZE_WEEKS} weeks, penalty "
                     f"{C.PELT_PENALTY_BETA}*log(n) on noise-standardised weekly means of value/seasonal median; sensitivity x{list(C.PELT_PENALTY_SENSITIVITY)}. "
                     "Retrospective labels only - never ground truth, never used for alerting."),
            "five_dates": {
                "event": "documented event date from events.json (null if no documented event matched)",
                "observation": "date of the data point on which the alert rule was satisfied",
                "availability": AVAILABILITY_NOTE,
                "detection": "date the rule fires on the data (= observation; retrospective)",
                "decision": "null: decisions belong to the simulated importer (engine), not the data layer",
            },
            "caveat": ("PortWatch counts are AIS-derived; in the 2026 Hormuz conflict dark/spoofed transits are "
                       "reported, so counts likely undercount (not a guaranteed bound). Hormuz 2026 is a live, "
                       "qualitative test; Red Sea 2023-24 is the formal holdout."),
        },
    }


def build(out_dir: Path = SIGNAL_OUT, snapshot_root: Path = SNAPSHOT_DIR, since: str = C.DEFAULT_SINCE) -> int:
    snap = latest_validated(snapshot_root)
    if snap is None:
        any_snap = latest_snapshot(snapshot_root)
        if any_snap is None:
            _status_files("NOT_FETCHED", "No PortWatch snapshot exists (fetch not run or refused).", out_dir)
            print("build_signal: NOT_FETCHED - wrote null signal files")
            return 0
        _status_files("VALIDATION_FAILED", f"Snapshot {rel(any_snap)} exists but has not passed validation.", out_dir)
        print("build_signal: VALIDATION_FAILED - wrote null signal files", file=sys.stderr)
        return 1

    manifest = read_json(snap / "manifest.json")
    snap_date = snapshot_date(snap)
    choke = typed(load_layer(snap, "chokepoints"), "chokepoints")
    ports = typed(load_layer(snap, "ports"), "ports")
    src = f"{SOURCE}; snapshot {rel(snap)} fetched {manifest['fetched_at_utc']}"
    common_notes = [C.PORTWATCH_TERMS_NOTE,
                    "AIS-derived estimates, preliminary and subject to revision. Port calls are vessel calls, not TEU.",
                    "null = no observation for that day (never zero-filled, never interpolated)."]

    choke_data, choke_primary = build_daily_file(choke, "chokepoints", since, CHOKEPOINT_OUT, CHOKEPOINT_MA7)
    port_data, port_primary = build_daily_file(ports, "ports", since, PORT_OUT, PORT_MA7)
    write_json(out_dir / "chokepoints_daily.json", envelope(
        "chokepoints_daily", "REAL", GENERATOR, src, choke_data, status="OK", snapshot_date=snap_date, attribution=C.PORTWATCH_ATTRIBUTION, transformation=C.PORTWATCH_TRANSFORMATION, terms_url=C.PORTWATCH_TERMS_URL,
        notes=common_notes + ["capacity_total = PortWatch field 'capacity' (unit as defined by PortWatch methodology)."]))
    write_json(out_dir / "ports_daily.json", envelope(
        "ports_daily", "REAL", GENERATOR, src, port_data, status="OK", snapshot_date=snap_date, attribution=C.PORTWATCH_ATTRIBUTION, transformation=C.PORTWATCH_TRANSFORMATION, terms_url=C.PORTWATCH_TERMS_URL,
        notes=common_notes + ["import/export are PortWatch modelled trade-volume estimates (metric tonnes per "
                              "PortWatch framing), not customs records."]))

    fresh = []
    fetched = pd.Timestamp(manifest["fetched_at_utc"]).tz_convert(None).normalize()
    for layer, df in (("chokepoints", choke), ("ports", ports)):
        for pid, name in C.LAYERS[layer]["ids"].items():
            last = df.loc[df["portid"] == pid, "date"].max()
            fresh.append({"portid": pid, "name": name, "layer": layer,
                          "latest_observation": last.strftime("%Y-%m-%d"),
                          "lag_days": int((fetched - last).days)})
    write_json(out_dir / "freshness.json", envelope(
        "freshness", "REAL", GENERATOR, src,
        {"fetched_at_utc": manifest["fetched_at_utc"], "snapshot_date": snap_date, "series": fresh,
         "update_cadence": "PortWatch states weekly updates (Tuesdays 9 AM ET); this project refreshes manually and infrequently"},
        status="OK", snapshot_date=snap_date, attribution=C.PORTWATCH_ATTRIBUTION, transformation=C.PORTWATCH_TRANSFORMATION, terms_url=C.PORTWATCH_TERMS_URL, notes=["lag_days = fetch date - latest observation date."]))

    names = {**C.CHOKEPOINTS, **C.PORTS}
    det = build_detection({**choke_primary, **port_primary}, names, snap_date)
    write_json(out_dir / "detection.json", envelope(
        "detection", "DERIVED", GENERATOR, src, det, status="OK", snapshot_date=snap_date, attribution=C.PORTWATCH_ATTRIBUTION, transformation=C.PORTWATCH_TRANSFORMATION, terms_url=C.PORTWATCH_TERMS_URL,
        notes=["Derived from REAL PortWatch counts. Thresholds fixed in pipeline/constants.py before scoring.",
               AVAILABILITY_NOTE]))
    print(f"build_signal: OK from {rel(snap)}")
    return 0


def main() -> int:
    return build()


if __name__ == "__main__":
    sys.exit(main())
