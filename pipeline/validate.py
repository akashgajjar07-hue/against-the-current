"""Hard validation of a PortWatch snapshot. Exit code 0 = PASS, 1 = FAIL, 2 = no snapshot.

Usage:
    python -m pipeline.validate                 # latest snapshot
    python -m pipeline.validate --snapshot data/snapshots/portwatch_2026-11-27

Checks (FAIL unless noted):
  manifest      - files present, sha256 matches manifest (no hand edits)
  schema        - every expected field present
  dates         - every date parses as YYYY-MM-DD, none before --since
  series        - every expected portid present, no unexpected portid
  duplicates    - no duplicate (portid, date)
  objectid      - ObjectId present, positive, unique (rows inserted by zero-filling or
                  reindexing have no service ObjectId)
  non_negative  - all count / capacity / tonnage fields >= 0, none missing
  integer       - all numeric fields integer-valued (interpolation produces fractions)
  coverage      - >= 95% of calendar days since --since per series; gaps are listed and
                  stay missing (never zero-filled)
  zero_runs     - WARN: >= 7 consecutive all-zero days in a series whose median is >= 10
  golden        - fixed values observed on 27 Nov 2026 (constants.GOLDEN_CHECKS)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from . import constants as C
from .common import REPO_ROOT, rel, sha256_file, read_json, utc_now_iso, write_json
from .snapshot import VALIDATION_FILE, latest_snapshot, load_layer

PASS, WARN, FAIL = "PASS", "WARN", "FAIL"


def _res(name: str, status: str, detail: str, **extra) -> dict:
    d = {"check": name, "status": status, "detail": detail}
    d.update(extra)
    return d


def gap_ranges(present: pd.DatetimeIndex, start: pd.Timestamp, end: pd.Timestamp) -> list[list[str]]:
    full = pd.date_range(start, end, freq="D")
    missing = full.difference(present)
    ranges: list[list[str]] = []
    if len(missing) == 0:
        return ranges
    run_start = prev = missing[0]
    for d in missing[1:]:
        if (d - prev).days == 1:
            prev = d
            continue
        ranges.append([run_start.strftime("%Y-%m-%d"), prev.strftime("%Y-%m-%d")])
        run_start = prev = d
    ranges.append([run_start.strftime("%Y-%m-%d"), prev.strftime("%Y-%m-%d")])
    return ranges


def validate_frame(df: pd.DataFrame, layer_key: str, since: str = C.DEFAULT_SINCE,
                   end_date: str | None = None, golden: list | None = None) -> list[dict]:
    """Validate one layer given as raw strings (as read from the snapshot CSV)."""
    spec = C.LAYERS[layer_key]
    out: list[dict] = []
    tag = layer_key

    missing_fields = [f for f in spec["fields"] if f not in df.columns]
    if missing_fields:
        out.append(_res(f"{tag}.schema", FAIL, f"missing fields: {missing_fields}"))
        return out  # nothing else is meaningful
    out.append(_res(f"{tag}.schema", PASS, f"{len(spec['fields'])} fields present"))

    if len(df) == 0:
        out.append(_res(f"{tag}.rows", FAIL, "no rows"))
        return out

    dates = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce")
    bad = int(dates.isna().sum())
    early = int((dates < pd.Timestamp(since)).sum())
    out.append(_res(f"{tag}.dates", FAIL if bad or early else PASS,
                    f"{bad} unparseable, {early} before {since}"))
    if bad:
        return out
    df = df.assign(_d=dates)

    got = set(df["portid"].unique())
    want = set(spec["ids"])
    st = PASS if got == want else FAIL
    out.append(_res(f"{tag}.series", st, f"missing={sorted(want - got)} unexpected={sorted(got - want)}"))

    dup = df.duplicated(subset=["portid", "_d"], keep=False)
    n_dup = int(dup.sum())
    out.append(_res(f"{tag}.duplicates", FAIL if n_dup else PASS, f"{n_dup} rows share a (portid, date)",
                    examples=df.loc[dup, ["portid", "date"]].head(5).values.tolist()))

    oid = pd.to_numeric(df["ObjectId"], errors="coerce")
    n_bad_oid = int((oid.isna() | (oid <= 0)).sum())
    n_dup_oid = int(oid.duplicated().sum())
    out.append(_res(f"{tag}.objectid", FAIL if (n_bad_oid or n_dup_oid) else PASS,
                    f"{n_bad_oid} missing/non-positive ObjectId, {n_dup_oid} duplicated "
                    "(rows not returned by the service, e.g. zero-filled, fail here)"))

    num = df[spec["numeric"]].apply(pd.to_numeric, errors="coerce")
    n_missing_num = int(num.isna().sum().sum())
    n_neg = int((num < 0).sum().sum())
    out.append(_res(f"{tag}.non_negative", FAIL if (n_neg or n_missing_num) else PASS,
                    f"{n_neg} negative values, {n_missing_num} missing/non-numeric values"))
    frac = num.notna() & (np.abs(num - np.round(num)) > 1e-9)
    n_frac = int(frac.sum().sum())
    out.append(_res(f"{tag}.integer", FAIL if n_frac else PASS,
                    f"{n_frac} non-integer values (service fields are integers; fractions imply interpolation)"))

    end = pd.Timestamp(end_date) if end_date else df["_d"].max()
    start = pd.Timestamp(since)
    n_days = (end - start).days + 1
    for pid in sorted(want & got):
        sub = df[df["portid"] == pid]
        present = pd.DatetimeIndex(sub["_d"].unique())
        present = present[(present >= start) & (present <= end)]
        cov = len(present) / n_days if n_days > 0 else 0.0
        gaps = gap_ranges(present, start, end)
        out.append(_res(f"{tag}.coverage.{pid}", PASS if cov >= C.COVERAGE_MIN else FAIL,
                        f"{len(present)}/{n_days} days ({cov:.4f}); {len(gaps)} gap(s); "
                        "missing days stay missing", coverage=round(cov, 4), gaps=gaps[:50],
                        last_date=sub["_d"].max().strftime("%Y-%m-%d")))

        primary = pd.to_numeric(sub.sort_values("_d")[spec["primary"]], errors="coerce").to_numpy()
        allzero = (num.loc[sub.sort_values("_d").index] == 0).all(axis=1).to_numpy()
        longest = run = 0
        for z in allzero:
            run = run + 1 if z else 0
            longest = max(longest, run)
        med = float(np.nanmedian(primary)) if len(primary) else 0.0
        st = WARN if (longest >= 7 and med >= 10) else PASS
        out.append(_res(f"{tag}.zero_runs.{pid}", st,
                        f"longest all-zero run {longest} days; series median {med:.1f}"))

    for g in (golden if golden is not None else C.GOLDEN_CHECKS):
        layer, pid, gdate, field, expected, severity = g
        if layer != layer_key:
            continue
        name = f"{tag}.golden.{pid}.{gdate}.{field}"
        row = df[(df["portid"] == pid) & (df["_d"] == pd.Timestamp(gdate))]
        if len(row) != 1:
            out.append(_res(name, severity, f"expected 1 row, found {len(row)}. HUMAN: inspect the fetch/"
                                            "PortWatch history before publishing", expected=expected, observed=None))
            continue
        observed = pd.to_numeric(row.iloc[0][field], errors="coerce")
        if observed == expected:
            out.append(_res(name, PASS, f"{field}={expected}", expected=expected, observed=int(observed)))
        else:
            out.append(_res(name, severity,
                            f"{field} observed {observed} != expected {expected}. Either PortWatch revised "
                            "history or the fetch is wrong. HUMAN: inspect at portwatch.imf.org; if it is a "
                            "documented revision, update constants.GOLDEN_CHECKS with a dated note.",
                            expected=expected, observed=None if pd.isna(observed) else float(observed)))
    return out


def validate_manifest(snap_dir: Path) -> list[dict]:
    out = []
    mpath = snap_dir / "manifest.json"
    if not mpath.exists():
        return [_res("manifest", FAIL, "manifest.json missing")]
    man = read_json(mpath)
    for key, spec in C.LAYERS.items():
        f = snap_dir / spec["csv"]
        entry = man.get("files", {}).get(spec["csv"])
        if not f.exists() or entry is None:
            out.append(_res(f"manifest.{spec['csv']}", FAIL, "file or manifest entry missing"))
            continue
        ok = sha256_file(f) == entry.get("sha256")
        out.append(_res(f"manifest.{spec['csv']}", PASS if ok else FAIL,
                        "sha256 matches" if ok else "sha256 MISMATCH: file changed after fetch"))
    return out


def validate_snapshot(snap_dir: Path, since: str = C.DEFAULT_SINCE, write: bool = True) -> dict:
    snap_dir = Path(snap_dir)
    results = validate_manifest(snap_dir)
    frames = {}
    for key in C.LAYERS:
        try:
            frames[key] = load_layer(snap_dir, key)
        except FileNotFoundError:
            results.append(_res(f"{key}.file", FAIL, "CSV missing"))
    # coverage end date = latest date in each layer (chokepoints and ports update separately)
    for key, df in frames.items():
        results.extend(validate_frame(df, key, since=since))
    n_fail = sum(r["status"] == FAIL for r in results)
    n_warn = sum(r["status"] == WARN for r in results)
    report = {
        "status": FAIL if n_fail else PASS,
        "validated_at_utc": utc_now_iso(),
        "snapshot": rel(snap_dir),
        "since": since,
        "n_fail": n_fail,
        "n_warn": n_warn,
        "checks": results,
    }
    if write:
        write_json(snap_dir / VALIDATION_FILE, report, max_bytes=None, indent=2)
    return report


def check_no_zero_fill(raw: pd.DataFrame, built_dates: list[str], built_values: list, portid: str) -> list[str]:
    """Return problems where the built series has a value on a day the snapshot lacks.
    raw: typed snapshot frame for one layer; built_values aligned with built_dates."""
    have = set(raw.loc[raw["portid"] == portid, "date"].dt.strftime("%Y-%m-%d"))
    probs = []
    for d, v in zip(built_dates, built_values):
        if d not in have and v is not None:
            probs.append(f"{portid} {d}: value {v} but no snapshot row (zero-fill/interpolation)")
    return probs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Validate a PortWatch snapshot")
    ap.add_argument("--snapshot", help="snapshot dir (default: latest)")
    ap.add_argument("--since", default=C.DEFAULT_SINCE)
    args = ap.parse_args(argv)
    snap = Path(args.snapshot) if args.snapshot else latest_snapshot()
    if snap is not None and not snap.is_absolute():
        snap = (REPO_ROOT / snap) if not snap.exists() else snap.resolve()
    if snap is None or not snap.exists():
        print("validate: no PortWatch snapshot found (NOT_FETCHED). Nothing to validate.", file=sys.stderr)
        return 2
    rep = validate_snapshot(snap, since=args.since)
    for r in rep["checks"]:
        if r["status"] != PASS:
            print(f"[{r['status']}] {r['check']}: {r['detail']}")
    print(f"validate {rep['snapshot']}: {rep['status']} ({rep['n_fail']} fail, {rep['n_warn']} warn)")
    return 0 if rep["status"] == PASS else 1


if __name__ == "__main__":
    sys.exit(main())
