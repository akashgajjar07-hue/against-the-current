"""Schema checks for site/data/model/*.json (CONTRACTS s.3-4)."""
import json
import math
import re
from pathlib import Path

import pytest

from atc.config import PROTOCOL_PATH, SITE_MODEL_DIR
from atc.experiments.run_all import protocol_sha256
from atc.export import MODEL_FILES

PROVENANCE = {"REAL", "DERIVED", "ASSUMED", "SIMULATED"}
META_KEYS = {"id", "provenance", "generated_at", "generator", "source", "notes", "protocol_sha256"}
FILES = sorted(SITE_MODEL_DIR.glob("*.json"))


def _walk(x, path="$"):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from _walk(v, f"{path}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from _walk(v, f"{path}[{i}]")
    else:
        yield path, x


def test_all_model_files_present():
    names = {p.stem for p in FILES}
    missing = set(MODEL_FILES) - names
    assert not missing, f"missing model files: {missing} (run python -m atc.experiments.run_all)"


@pytest.mark.parametrize("path", FILES, ids=[p.name for p in FILES])
def test_envelope(path: Path):
    assert path.stat().st_size < 500_000
    doc = json.loads(path.read_text())
    assert set(doc) == {"meta", "data"}
    meta = doc["meta"]
    assert META_KEYS <= set(meta), META_KEYS - set(meta)
    assert meta["id"] == path.stem
    assert meta["provenance"] in PROVENANCE
    assert meta["generator"] == "engine/atc/export.py"
    assert re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$", meta["generated_at"])
    assert isinstance(meta["notes"], list) and meta["notes"]
    assert re.match(r"^[0-9a-f]{64}$", meta["protocol_sha256"])
    assert doc["data"] is not None


@pytest.mark.parametrize("path", FILES, ids=[p.name for p in FILES])
def test_protocol_sha_matches_frozen_file(path: Path):
    meta = json.loads(path.read_text())["meta"]
    assert meta["protocol_sha256"] == protocol_sha256(PROTOCOL_PATH)
    recorded = (PROTOCOL_PATH.parent / "PROTOCOL_SHA256.txt").read_text().split()[0]
    assert recorded == meta["protocol_sha256"]


@pytest.mark.parametrize("path", FILES, ids=[p.name for p in FILES])
def test_no_nan_and_valid_provenance(path: Path):
    doc = json.loads(path.read_text())
    for p, v in _walk(doc):
        if isinstance(v, float):
            assert math.isfinite(v), p
        if p.endswith(".provenance"):
            assert v in PROVENANCE, (p, v)


@pytest.mark.parametrize("path", FILES, ids=[p.name for p in FILES])
def test_costs_nonnegative(path: Path):
    doc = json.loads(path.read_text())
    cost_keys = ("mean", "cvar95", "var95", "p50", "spend", "sd", "air_freight", "acquisition")
    for p, v in _walk(doc["data"]):
        leaf = p.rsplit(".", 1)[-1]
        if leaf in cost_keys and isinstance(v, (int, float)):
            assert v >= 0, p
        if leaf in ("fill", "p_better") and isinstance(v, (int, float)):
            assert 0 <= v <= 1, p


def test_domino_shape():
    doc = json.loads((SITE_MODEL_DIR / "domino.json").read_text())["data"]
    st = doc["stages"]
    assert [s["n"] for s in st] == list(range(1, 11))
    for s in st:
        assert {"n", "title", "provenance", "value", "unit", "formula_text", "inputs", "explanation"} <= set(s)
        for i in s["inputs"]:
            assert {"name", "value", "provenance", "source"} <= set(i)
    for s in st[:2]:
        assert s["value"] is None and s["fill_from"]["source"] == "signal"
    for s in st[7:]:
        assert s["provenance"] == "SIMULATED" and s["value"] is not None


def test_frontier_shape():
    doc = json.loads((SITE_MODEL_DIR / "frontier.json").read_text())["data"]
    for cid in ("A", "B"):
        for model in ("independent", "correlated"):
            m = doc["cases"][cid]["models"][model]
            assert [p["q"] for p in m["points"]] == doc["q_grid"]
            for p in m["points"]:
                assert p["label"] in {"optimiser_material", "no_material_difference", "heuristic_better"}
                assert all(isinstance(v, int) for v in p["P5r"]["air"].values())
