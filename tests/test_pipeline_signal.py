"""build_signal tests. SYNTHETIC snapshots live in pytest tmp dirs; outputs go to tmp dirs, never site/."""
from __future__ import annotations

import json

import pandas as pd

from test_pipeline_fixtures import HORMUZ_INJECT, REPO, write_synthetic_snapshot

from pipeline import build_signal
from pipeline import constants as C
from pipeline.validate import validate_snapshot

FILES = ["chokepoints_daily", "ports_daily", "freshness", "detection"]


def load(out, name):
    return json.loads((out / f"{name}.json").read_text())


def test_not_fetched_writes_null_files(tmp_path):
    out = tmp_path / "signal"
    assert build_signal.build(out_dir=out, snapshot_root=tmp_path / "none") == 0
    for f in FILES:
        d = load(out, f)
        assert d["data"] is None and d["meta"]["status"] == "NOT_FETCHED"
        assert {"id", "provenance", "generated_at", "generator", "source", "notes"} <= set(d["meta"])


def test_unvalidated_snapshot_gives_validation_failed(tmp_path):
    root = tmp_path / "snaps"
    write_synthetic_snapshot(root)
    out = tmp_path / "signal"
    assert build_signal.build(out_dir=out, snapshot_root=root) == 1
    assert load(out, "detection")["meta"]["status"] == "VALIDATION_FAILED"
    assert load(out, "chokepoints_daily")["data"] is None


def test_end_to_end_synthetic(tmp_path, monkeypatch):
    monkeypatch.setattr(C, "GOLDEN_CHECKS", [])  # synthetic data cannot match the real golden values
    root = tmp_path / "snaps"
    gap = ["2024-02-10", "2024-02-11"]
    snap = write_synthetic_snapshot(root, drop_days={"chokepoint4": gap})
    assert validate_snapshot(snap)["status"] == "PASS"
    out = tmp_path / "signal"
    assert build_signal.build(out_dir=out, snapshot_root=root) == 0
    assert str(REPO / "site") not in str(out)

    for f in FILES:
        p = out / f"{f}.json"
        assert p.stat().st_size < 500 * 1024, f"{f} is {p.stat().st_size} bytes"
        assert load(out, f)["meta"]["status"] == "OK"

    ch = load(out, "chokepoints_daily")["data"]
    i = ch["dates"].index("2024-02-10")
    bab = next(s for s in ch["series"] if s["portid"] == "chokepoint4")
    assert bab["values"]["n_total"][i] is None and bab["values"]["n_total"][i + 1] is None  # gap stays null
    assert bab["missing_days"] == 2
    assert all(len(v) == len(ch["dates"]) for s in ch["series"] for v in s["values"].values())

    fr = load(out, "freshness")["data"]
    jebel = next(s for s in fr["series"] if s["portid"] == "port744")
    assert jebel["latest_observation"] == "2026-11-20" and jebel["lag_days"] == 7

    det = load(out, "detection")["data"]
    rs = next(h for h in det["holdouts"] if h["id"] == "red_sea_2023")
    prim = next(s for s in rs["series"] if s["role"] == "primary")
    assert prim["detected"] and prim["direction"] == "drop"
    assert prim["five_dates"]["event"] == "2023-11-17"
    assert prim["five_dates"]["availability"] == "2026-11-27"
    assert prim["five_dates"]["decision"] is None
    hz = next(h for h in det["holdouts"] if h["id"] == "hormuz_2026")
    assert next(s for s in hz["series"] if s["role"] == "primary")["detected"]
    for s in det["series"]:
        assert len(s["z"]) > 0
        for al in s["alerts"]:
            assert set(al["five_dates"]) == {"event", "observation", "availability", "detection", "decision"}
