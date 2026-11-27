"""Validator tests on SYNTHETIC frames (never written to site/)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from test_pipeline_fixtures import synthetic_layer, write_synthetic_snapshot

from pipeline import constants as C
from pipeline.snapshot import typed
from pipeline.validate import check_no_zero_fill, validate_frame, validate_snapshot


def statuses(results, prefix):
    return {r["check"]: r["status"] for r in results if r["check"].startswith(prefix)}


def fails(results):
    return [r["check"] for r in results if r["status"] == "FAIL"]


def test_clean_synthetic_passes():
    res = validate_frame(synthetic_layer("chokepoints"), "chokepoints", golden=[])
    assert fails(res) == []


def test_duplicates_caught():
    df = synthetic_layer("chokepoints")
    dup = df.iloc[[10]].copy()
    dup["ObjectId"] = str(10_000_000)
    res = validate_frame(pd.concat([df, dup]), "chokepoints", golden=[])
    assert "chokepoints.duplicates" in fails(res)


def test_negative_caught():
    df = synthetic_layer("ports")
    df.loc[df.index[5], "portcalls"] = "-1"
    assert "ports.non_negative" in fails(validate_frame(df, "ports", golden=[]))


def test_zero_filling_caught():
    """Simulate a bad pipeline that reindexes to a full calendar and fills gaps with 0."""
    gap = [d.strftime("%Y-%m-%d") for d in pd.date_range("2022-03-01", "2022-03-20")]
    df = synthetic_layer("chokepoints", drop_days={"chokepoint6": gap})
    sub = df[df["portid"] == "chokepoint6"].set_index("date")
    full = pd.date_range(C.DEFAULT_SINCE, sub.index.max()).strftime("%Y-%m-%d")
    filled = sub.reindex(full).fillna("0").reset_index().rename(columns={"index": "date"})
    filled["portid"] = "chokepoint6"
    bad = pd.concat([df[df["portid"] != "chokepoint6"], filled])[df.columns]
    res = validate_frame(bad, "chokepoints", golden=[])
    assert "chokepoints.objectid" in fails(res)


def test_interpolation_caught():
    df = synthetic_layer("chokepoints")
    df.loc[df.index[100], "n_total"] = "41.5"
    assert "chokepoints.integer" in fails(validate_frame(df, "chokepoints", golden=[]))


def test_coverage_gap_fails_and_is_reported():
    gap = [d.strftime("%Y-%m-%d") for d in pd.date_range("2021-01-01", "2021-07-31")]
    res = validate_frame(synthetic_layer("ports", drop_days={"port561": gap}), "ports", golden=[])
    cov = next(r for r in res if r["check"] == "ports.coverage.port561")
    assert cov["status"] == "FAIL"
    assert ["2021-01-01", "2021-07-31"] in cov["gaps"]


def test_small_gap_passes_but_listed():
    gap = ["2020-05-05", "2020-05-06"]
    res = validate_frame(synthetic_layer("ports", drop_days={"port744": gap}), "ports", golden=[])
    cov = next(r for r in res if r["check"] == "ports.coverage.port744")
    assert cov["status"] == "PASS" and cov["gaps"] == [["2020-05-05", "2020-05-06"]]


def test_schema_missing_field_fails():
    df = synthetic_layer("chokepoints").drop(columns=["n_tanker"])
    assert "chokepoints.schema" in fails(validate_frame(df, "chokepoints", golden=[]))


def test_golden_checks():
    df = synthetic_layer("chokepoints")
    v = int(df[(df.portid == "chokepoint6") & (df.date == "2025-10-10")]["n_total"].iloc[0])
    ok = validate_frame(df, "chokepoints", golden=[("chokepoints", "chokepoint6", "2025-10-10", "n_total", v, "FAIL")])
    assert statuses(ok, "chokepoints.golden") == {"chokepoints.golden.chokepoint6.2025-10-10.n_total": "PASS"}
    bad = validate_frame(df, "chokepoints", golden=[("chokepoints", "chokepoint6", "2025-10-10", "n_total", v + 1, "FAIL")])
    r = next(x for x in bad if "golden" in x["check"])
    assert r["status"] == "FAIL" and "HUMAN" in r["detail"]
    warn = validate_frame(df, "chokepoints", golden=[("chokepoints", "chokepoint6", "2025-10-10", "n_total", v + 1, "WARN")])
    assert next(x for x in warn if "golden" in x["check"])["status"] == "WARN"
    missing = validate_frame(df, "chokepoints", golden=[("chokepoints", "chokepoint6", "2018-10-10", "n_total", 1, "FAIL")])
    assert next(x for x in missing if "golden" in x["check"])["status"] == "FAIL"


def test_golden_constants_match_research_notes():
    expected = {
        ("chokepoint6", "2025-10-10"): 69, ("chokepoint6", "2026-10-10"): 4,
        ("chokepoint4", "2025-10-10"): 34, ("chokepoint4", "2026-10-10"): 22,
        ("chokepoint7", "2025-10-10"): 110, ("chokepoint7", "2026-10-10"): 66,
        ("port744", "2025-10-10"): 26, ("port744", "2026-10-10"): 9,
        ("port2025", "2025-10-10"): 13, ("port2025", "2026-10-10"): 1,
    }
    got = {(g[1], g[2]): g[4] for g in C.GOLDEN_CHECKS}
    assert got == expected


def test_real_golden_fails_on_synthetic_snapshot(tmp_path):
    """Synthetic data cannot pass the real golden checks - proves they are active."""
    snap = write_synthetic_snapshot(tmp_path)
    rep = validate_snapshot(snap, write=False)
    assert rep["status"] == "FAIL"
    assert any("golden" in r["check"] and r["status"] == "FAIL" for r in rep["checks"])


def test_manifest_hash_mismatch(tmp_path, monkeypatch):
    monkeypatch.setattr(C, "GOLDEN_CHECKS", [])
    snap = write_synthetic_snapshot(tmp_path)
    assert validate_snapshot(snap, write=False)["status"] == "PASS"
    with open(snap / "ports.csv", "a") as fh:
        fh.write("\n")
    rep = validate_snapshot(snap, write=False)
    assert any(r["check"] == "manifest.ports.csv" and r["status"] == "FAIL" for r in rep["checks"])


def test_check_no_zero_fill():
    gap = ["2020-02-02"]
    raw = typed(synthetic_layer("chokepoints", drop_days={"chokepoint1": gap}), "chokepoints")
    dates = ["2020-02-01", "2020-02-02", "2020-02-03"]
    assert check_no_zero_fill(raw, dates, [5, None, 7], "chokepoint1") == []
    assert check_no_zero_fill(raw, dates, [5, 0, 7], "chokepoint1")
