"""SYNTHETIC fixtures for pipeline tests.

Everything generated here is clearly synthetic (portname prefixed "SYNTHETIC", manifest
source "SYNTHETIC TEST FIXTURE") and is only ever written to pytest tmp directories,
never to site/ or data/.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from pipeline import constants as C  # noqa: E402
from pipeline.common import sha256_file  # noqa: E402

SYN_START = "2019-01-01"
SYN_END_CHOKE = "2026-11-22"
SYN_END_PORTS = "2026-11-20"
RED_SEA_INJECT = "2023-11-20"   # synthetic drop start for chokepoint4 (documented onset is 17 Nov 2023)
HORMUZ_INJECT = "2026-03-01"

LEVELS = {"chokepoint1": 50, "chokepoint4": 60, "chokepoint6": 100, "chokepoint7": 80,
          "port744": 25, "port2025": 12, "port362": 14, "port561": 3}


def synthetic_daily(level: float, start: str, end: str, seed: int, shocks: list[tuple[str, float]] = ()) -> pd.Series:
    """Poisson counts around a level with mild annual seasonality; shocks = [(date, multiplier)] applied from date on."""
    rng = np.random.default_rng(seed)
    idx = pd.date_range(start, end, freq="D")
    lam = level * (1 + 0.08 * np.sin(2 * np.pi * idx.day_of_year.to_numpy() / 365.25))
    for d, mult in shocks:
        lam = np.where(idx >= pd.Timestamp(d), lam * mult, lam)
    return pd.Series(rng.poisson(lam).astype(float), index=idx)


def _shocks(pid: str) -> list:
    if pid == "chokepoint4":
        return [(RED_SEA_INJECT, 0.4)]
    if pid == "chokepoint1":
        return [(RED_SEA_INJECT, 0.55)]
    if pid == "chokepoint7":
        return [(RED_SEA_INJECT, 1.6)]
    if pid == "chokepoint6":
        return [(HORMUZ_INJECT, 0.08)]
    if pid in ("port744", "port2025"):
        return [(HORMUZ_INJECT, 0.3)]
    if pid in ("port362", "port561"):
        return [(HORMUZ_INJECT, 2.5)]
    return []


def synthetic_layer(layer: str, drop_days: dict | None = None) -> pd.DataFrame:
    """Raw-string frame in snapshot CSV format. drop_days: {portid: [dates]} rows to omit (gaps)."""
    spec = C.LAYERS[layer]
    end = SYN_END_CHOKE if layer == "chokepoints" else SYN_END_PORTS
    rows = []
    oid = 1
    for k, (pid, name) in enumerate(spec["ids"].items()):
        s = synthetic_daily(LEVELS[pid], SYN_START, end, seed=100 + k, shocks=_shocks(pid))
        skip = set((drop_days or {}).get(pid, []))
        for d, v in s.items():
            ds = d.strftime("%Y-%m-%d")
            if ds in skip:
                continue
            r = {"date": ds, "year": d.year, "month": d.month, "day": d.day, "portid": pid,
                 "portname": f"SYNTHETIC {name}", "ObjectId": oid}
            oid += 1
            v = int(v)
            if layer == "chokepoints":
                for f in spec["numeric"]:
                    r[f] = 0
                r.update({"n_total": v, "n_container": v // 3, "n_tanker": v // 3, "n_cargo": v - v // 3,
                          "capacity": v * 41000, "capacity_container": (v // 3) * 60000})
            else:
                r.update({"country": "SYNTHETIC", "ISO3": "ARE"})
                for f in spec["numeric"]:
                    r[f] = 0
                r.update({"portcalls": v, "portcalls_container": v // 2, "portcalls_cargo": v,
                          "import": v * 16000 + 3, "export": v * 9000 + 7,
                          "import_container": (v // 2) * 15000, "export_container": (v // 2) * 8000})
            rows.append(r)
    df = pd.DataFrame(rows)[spec["fields"]]
    return df.astype(str)


def write_synthetic_snapshot(root: Path, snap_date: str = "2026-11-27", drop_days: dict | None = None) -> Path:
    d = Path(root) / f"portwatch_{snap_date}"
    d.mkdir(parents=True)
    man = {"source": "SYNTHETIC TEST FIXTURE", "fetched_at_utc": f"{snap_date}T10:00:00Z", "snapshot_date": snap_date,
           "since": SYN_START, "files": {}}
    for layer, spec in C.LAYERS.items():
        df = synthetic_layer(layer, drop_days)
        p = d / spec["csv"]
        df.to_csv(p, index=False, quoting=csv.QUOTE_MINIMAL)
        man["files"][spec["csv"]] = {"rows": len(df), "sha256": sha256_file(p)}
    (d / "manifest.json").write_text(json.dumps(man, indent=2))
    return d


def test_fixture_is_marked_synthetic(tmp_path):
    snap = write_synthetic_snapshot(tmp_path)
    df = pd.read_csv(snap / "chokepoints.csv", dtype=str)
    assert df["portname"].str.startswith("SYNTHETIC").all()
    assert json.loads((snap / "manifest.json").read_text())["source"] == "SYNTHETIC TEST FIXTURE"
    assert str(REPO / "site") not in str(snap)
