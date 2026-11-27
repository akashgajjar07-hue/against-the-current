"""Geography tests: built GeoJSON validity/size and searoute routing rules."""
from __future__ import annotations

import json

import pytest
from shapely.geometry import shape

from test_pipeline_fixtures import REPO

from pipeline import build_geo as G

GEO = REPO / "site" / "data" / "geo"


def _load(name):
    p = GEO / name
    if not p.exists():
        pytest.skip(f"{name} not built yet (run python -m pipeline.build_geo)")
    return p, json.loads(p.read_text())


def _check_fc(fc, bbox=None):
    assert fc["type"] == "FeatureCollection" and fc["features"]
    for f in fc["features"]:
        assert f["type"] == "Feature"
        g = shape(f["geometry"])
        assert g.is_valid and not g.is_empty, f.get("properties")
        if bbox:
            minx, miny, maxx, maxy = g.bounds
            assert minx >= bbox[0] - 1e-6 and miny >= bbox[1] - 1e-6 and maxx <= bbox[2] + 1e-6 and maxy <= bbox[3] + 1e-6


def test_region_valid_and_small():
    p, doc = _load("region.json")
    assert p.stat().st_size < 400 * 1024
    assert doc["meta"]["provenance"] == "REAL"
    _check_fc(doc["data"]["region"], G.REGION_BBOX)
    _check_fc(doc["data"]["uae_detail_land"], G.DETAIL_BBOX)
    _check_fc(doc["data"]["uae_detail_borders"], G.DETAIL_BBOX)


def test_places_sourced():
    _, doc = _load("places.json")
    places = {p["id"]: p for p in doc["data"]["places"]}
    need = {"jebel_ali", "khalifa_port", "kezad", "icad", "fujairah", "khor_fakkan", "sohar", "salalah",
            "jeddah", "hormuz", "bab_el_mandeb", "suez", "cape"}
    assert need <= set(places)
    for p in places.values():
        assert p["sources"] and all(s["url"].startswith("https://") for s in p["sources"])
        assert any(s["used"] for s in p["sources"])
    for pid in ("khalifa_port", "kezad", "icad", "hormuz"):
        assert places[pid]["approximate"] is True
    # cross-check: where two sources exist they agree within 25 km
    for p in places.values():
        assert all(s["km_from_used"] < 25 for s in p["sources"]), p["id"]


def test_routes_rules_offline():
    places = {p["id"]: p for p in G.resolve_places(G.GEO_RAW_DIR / G.NE_FILES["ne_10m_ports"])} \
        if (G.GEO_RAW_DIR / G.NE_FILES["ne_10m_ports"]).exists() else None
    if places is None:
        pytest.skip("Natural Earth ports not cached")
    routes = {f["properties"]["id"]: f["properties"] for f in G.compute_routes(places)}
    suez, cape = routes["rtm_jea_suez"], routes["rtm_jea_cape"]
    assert cape["distance_nm"] > suez["distance_nm"]
    assert "panama" not in cape["traversed_passages"] and "suez" not in cape["traversed_passages"]
    assert "south_africa" in cape["traversed_passages"]
    assert {"panama", "suez", "babalmandab"} <= set(cape["restrictions"])
    assert "suez" in suez["traversed_passages"]
    assert "ormuz" in routes["sha_jea"]["traversed_passages"]
    assert "ormuz" not in routes["sha_kfk"]["traversed_passages"]
    assert "ormuz" not in routes["sha_fjr"]["traversed_passages"]


def test_routes_file():
    p, doc = _load("routes.json")
    assert p.stat().st_size < 500 * 1024
    sea = doc["data"]["sea_routes"]
    _check_fc(sea)
    for f in sea["features"]:
        assert f["geometry"]["type"] == "LineString"
        assert f["properties"]["provenance"] == "DERIVED"
        assert "not for navigation" in f["properties"]["note"]
    inland = doc["data"]["inland_corridors"]
    _check_fc(inland)
    for f in inland["features"]:
        pr = f["properties"]
        assert pr["geometry_kind"] == "SCHEMATIC" and pr["sources"] and pr["distance_km"] is None
        assert pr["status"] in {"operational", "announced", "under_construction"}
