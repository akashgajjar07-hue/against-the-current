"""Locate and load PortWatch snapshots written by pipeline.portwatch."""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from . import constants as C
from .common import SNAPSHOT_DIR, read_json

SNAP_RE = re.compile(r"^portwatch_(\d{4}-\d{2}-\d{2})$")
VALIDATION_FILE = "VALIDATION.json"


def list_snapshots(root: Path = SNAPSHOT_DIR) -> list[Path]:
    if not root.exists():
        return []
    snaps = [p for p in root.iterdir() if p.is_dir() and SNAP_RE.match(p.name) and (p / "manifest.json").exists()]
    return sorted(snaps, key=lambda p: p.name)


def snapshot_date(path: Path) -> str:
    m = SNAP_RE.match(Path(path).name)
    if not m:
        raise ValueError(f"not a snapshot dir: {path}")
    return m.group(1)


def latest_snapshot(root: Path = SNAPSHOT_DIR) -> Path | None:
    snaps = list_snapshots(root)
    return snaps[-1] if snaps else None


def latest_validated(root: Path = SNAPSHOT_DIR) -> Path | None:
    for p in reversed(list_snapshots(root)):
        v = p / VALIDATION_FILE
        if v.exists() and read_json(v).get("status") == "PASS":
            return p
    return None


def load_layer(snap_dir: Path, layer_key: str) -> pd.DataFrame:
    """Load a snapshot CSV as raw strings (validation parses explicitly)."""
    spec = C.LAYERS[layer_key]
    return pd.read_csv(Path(snap_dir) / spec["csv"], dtype=str, keep_default_na=False, na_values=[""])


def typed(df: pd.DataFrame, layer_key: str) -> pd.DataFrame:
    """Parse dates and numerics of an already-validated frame."""
    spec = C.LAYERS[layer_key]
    out = df.copy()
    out["date"] = pd.to_datetime(out["date"], format="%Y-%m-%d")
    for col in spec["numeric"]:
        out[col] = pd.to_numeric(out[col])
    return out
