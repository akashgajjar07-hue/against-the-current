"""Evidence timeline tests."""
from __future__ import annotations

import json
from datetime import date

from test_pipeline_fixtures import REPO

from pipeline import build_evidence as E


def test_events_rules():
    events = E.load_events()
    assert 25 <= len(events) <= 45
    assert E.check_events(events) == []
    for e in events:
        assert str(e["source_url"]).startswith("https://")
        assert isinstance(e["date"], date)
        assert len(e["summary"].split()) <= 30


def test_conflicts_recorded():
    events = {e["id"]: e for e in E.load_events()}
    adp = events["ad-ports-q3-2026"]["conflict"]
    assert "767" in adp and "975" in adp
    assert "106" in events["ukmto-transits-week-18-nov"]["conflict"]
    assert "138" in events["imo-138-incidents"]["conflict"]


def test_required_corridor_events_present():
    ids = {e["id"] for e in E.load_events()}
    for eid in ("dubai-customs-notice-03-2026", "ad-ports-land-bridge", "fujairah-icad-rail-launch",
                "ad-ports-q3-2026", "unctad-rmt-2026", "red-sea-crisis-period-start", "hormuz-strikes-closure"):
        assert eid in ids


def test_build_to_tmp(tmp_path):
    assert E.build(out_dir=tmp_path) == 0
    ev = json.loads((tmp_path / "events.json").read_text())
    assert ev["data"]["counts"]["total"] == len(E.load_events())
    dates = [e["date"] for e in ev["data"]["events"]]
    assert dates == sorted(dates)
    src = json.loads((tmp_path / "sources.json").read_text())
    assert src["data"]["count"] > 10


def test_bad_event_rejected():
    bad = [{"id": "x", "date": None, "date_precision": "day", "category": "hormuz", "title": "t",
            "summary": "word " * 31, "source_name": "s", "source_url": "http://x", "published": None,
            "confidence": "sure", "series": ["nope"]}]
    errs = " ".join(E.check_events(bad))
    for frag in ("date is null", "https", "words", "confidence", "unknown series"):
        assert frag in errs
