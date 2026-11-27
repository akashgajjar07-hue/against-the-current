"""Build site/data/geo/{region.json, places.json, routes.json}.

* Natural Earth (public domain) GeoJSON downloaded from github.com/nvkelso/natural-earth-vector
  into data/geo/raw/ (cached; sha256 recorded in data/geo/manifest.json).
* Sea routes from the searoute package (offline). Restrictions are always explicit
  (searoute silently falls back to Panama if only Suez is restricted).
* Inland corridors are SCHEMATIC straight lines between endpoints; road/rail distances
  are omitted because no authoritative source was found in research.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import requests
import searoute as sr
import shapely
from shapely.geometry import box, mapping, shape, Point

from . import constants as C
from .common import GEO_OUT, GEO_RAW_DIR, DATA_DIR, envelope, rel, sha256_file, utc_now_iso, write_json

GENERATOR = "pipeline/build_geo.py"
NE_BASE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
NE_LICENCE_URL = "https://github.com/nvkelso/natural-earth-vector/blob/master/LICENSE.md"
NE_FILES = {
    "ne_50m_admin_0_countries": "ne_50m_admin_0_countries.geojson",
    "ne_10m_land": "ne_10m_land.geojson",
    "ne_10m_admin_0_boundary_lines_land": "ne_10m_admin_0_boundary_lines_land.geojson",
    "ne_10m_ports": "ne_10m_ports.geojson",
}
REGION_BBOX = (30.0, 0.0, 80.0, 35.0)      # lon_min, lat_min, lon_max, lat_max
DETAIL_BBOX = (51.0, 22.0, 57.0, 27.0)
REGION_TOL, REGION_DP = 0.01, 3
DETAIL_TOL, DETAIL_DP = 0.0008, 4
REGION_MAX_BYTES = 400 * 1024
ASSUMED_SPEED_KN = 16.0  # ASSUMED container slow-steaming speed (research: 14-18 kn); searoute default 24 kn is unrealistic

# --------------------------------------------------------------------------- places
# Coordinates are read at build time from Natural Earth ne_10m_ports (by name) or the
# searoute package's UN/LOCODE port list. Places in neither are transcribed from the cited
# Wikipedia page (DMS kept for checking) and flagged approximate.
SEAROUTE_PORTS_NOTE = "searoute 1.6.0 package file searoute/data/ports.geojson (Apache-2.0), keyed by UN/LOCODE"
PLACES = [
    {"id": "jebel_ali", "name": "Jebel Ali", "kind": "port", "portwatch_id": "port744", "locode": "AEJEA",
     "primary": "searoute", "inside_hormuz": True},
    {"id": "khalifa_port", "name": "Khalifa Port", "kind": "port", "portwatch_id": "port2025", "locode": None,
     "primary": "wikipedia", "inside_hormuz": True,
     "wiki": {"url": "https://en.wikipedia.org/wiki/Khalifa_Port", "dms": "24°50′00″N 54°40′00″E", "lat": 24.83333, "lon": 54.66667},
     "precision": "port area (~km)"},
    {"id": "kezad", "name": "KEZAD (Khalifa Economic Zones Abu Dhabi)", "kind": "inland", "primary": "wikipedia",
     "inside_hormuz": True,
     "wiki": {"url": "https://en.wikipedia.org/wiki/Khalifa_Economic_Zones_Abu_Dhabi", "dms": "24°43′N 54°51′E", "lat": 24.717, "lon": 54.850},
     "precision": "zone-level; KEZAD has several clusters, this is the page's single point"},
    {"id": "icad", "name": "ICAD (Industrial City of Abu Dhabi, Musaffah)", "kind": "inland", "primary": "wikipedia",
     "inside_hormuz": True,
     "wiki": {"url": "https://en.wikipedia.org/wiki/Mussafah", "dms": "24°20′N 54°31′E", "lat": 24.333, "lon": 54.517},
     "precision": "district-level: Musaffah coordinates; the page states Musaffah is the site of the Abu Dhabi Industrial City. ICAD's own terminal location not sourced"},
    {"id": "fujairah", "name": "Fujairah", "kind": "port", "portwatch_id": "port362", "locode": "AEFJR",
     "ne_name": "Al Fujayrah", "primary": "ne", "inside_hormuz": False},
    {"id": "khor_fakkan", "name": "Khor Fakkan", "kind": "port", "portwatch_id": "port561", "locode": "AEKLF",
     "primary": "searoute", "inside_hormuz": False},
    {"id": "sohar", "name": "Sohar", "kind": "port", "locode": "OMSOH", "ne_name": "Sohar", "primary": "ne", "inside_hormuz": False},
    {"id": "salalah", "name": "Salalah", "kind": "port", "locode": "OMSLL", "ne_name": "Salalah", "primary": "ne", "inside_hormuz": False},
    {"id": "jeddah", "name": "Jeddah", "kind": "port", "locode": "SAJED", "ne_name": "Jeddah", "primary": "ne", "inside_hormuz": False},
    {"id": "rotterdam", "name": "Rotterdam", "kind": "origin_port", "locode": "NLRTM", "ne_name": "Rotterdam", "primary": "searoute"},
    {"id": "shanghai", "name": "Shanghai", "kind": "origin_port", "locode": "CNSHA", "ne_name": "Shanghai", "primary": "searoute"},
    {"id": "hormuz", "name": "Strait of Hormuz", "kind": "chokepoint", "portwatch_id": "chokepoint6", "primary": "wikipedia",
     "wiki": {"url": "https://en.wikipedia.org/wiki/Strait_of_Hormuz", "dms": "26°36′N 56°30′E", "lat": 26.6, "lon": 56.5},
     "precision": "label point for the strait"},
    {"id": "bab_el_mandeb", "name": "Bab el-Mandeb", "kind": "chokepoint", "portwatch_id": "chokepoint4", "primary": "wikipedia",
     "wiki": {"url": "https://en.wikipedia.org/wiki/Bab-el-Mandeb", "dms": "12°35′N 43°20′E", "lat": 12.583, "lon": 43.333},
     "precision": "label point for the strait"},
    {"id": "suez", "name": "Suez Canal", "kind": "chokepoint", "portwatch_id": "chokepoint1", "primary": "wikipedia",
     "wiki": {"url": "https://en.wikipedia.org/wiki/Suez_Canal", "dms": "30°20′N 32°23′E (Great Bitter Lake)", "lat": 30.333, "lon": 32.383},
     "precision": "mid-canal marker (Great Bitter Lake coordinates listed on the Suez Canal page)"},
    {"id": "cape", "name": "Cape of Good Hope", "kind": "chokepoint", "portwatch_id": "chokepoint7", "primary": "wikipedia",
     "wiki": {"url": "https://en.wikipedia.org/wiki/Cape_Point", "dms": "34°21′26″S 18°29′51″E (Cape Point)", "lat": -34.35722, "lon": 18.49750},
     "precision": "Cape Point coordinates; the Cape of Good Hope page gives none and says the cape is ~2.3 km west of Cape Point. Outside the region bbox"},
]

ROUTES = [
    {"id": "rtm_jea_suez", "label": "Rotterdam → Jebel Ali via Suez", "from": "rotterdam", "to": "jebel_ali",
     "restrictions": ["northwest"], "must": ["suez", "babalmandab", "ormuz"], "must_not": ["south_africa", "panama"]},
    {"id": "rtm_jea_cape", "label": "Rotterdam → Jebel Ali via Cape of Good Hope", "from": "rotterdam", "to": "jebel_ali",
     "restrictions": ["northwest", "suez", "babalmandab", "panama"], "must": ["south_africa", "ormuz"],
     "must_not": ["suez", "babalmandab", "panama"]},
    {"id": "sha_jea", "label": "Shanghai → Jebel Ali (via Malacca, Hormuz)", "from": "shanghai", "to": "jebel_ali",
     "restrictions": ["northwest"], "must": ["malacca", "ormuz"], "must_not": ["suez", "panama"]},
    {"id": "sha_kfk", "label": "Shanghai → Khor Fakkan", "from": "shanghai", "to": "khor_fakkan",
     "restrictions": ["northwest"], "must": ["malacca"], "must_not": ["ormuz", "suez", "panama"]},
    {"id": "sha_fjr", "label": "Shanghai → Fujairah", "from": "shanghai", "to": "fujairah",
     "restrictions": ["northwest"], "must": ["malacca"], "must_not": ["ormuz", "suez", "panama"]},
    {"id": "sha_khl", "label": "Shanghai → Khalifa Port", "from": "shanghai", "to": "khalifa_port",
     "restrictions": ["northwest"], "must": ["malacca", "ormuz"], "must_not": ["suez", "panama"]},
]

TAMIMI = ("Al Tamimi & Co, 18 Mar 2026 (Dubai Customs Notice 03/2026)",
          "https://www.tamimi.com/news/uae-bonded-trucking-to-jebel-ali-via-khorfakkan-fujairah/")
ADPORTS = ("AD Ports Group, 16 Apr 2026",
           "https://www.adportsgroup.com/en/news-and-media/2026/04/16/ad-ports-group-leverages-integrated-logistics-network-to-ensure-trade-resilience")
KT_RAIL = ("Khaleej Times, 1 Oct 2025",
           "https://www.khaleejtimes.com/business/infrastructure/etihad-rail-customs-corridor-project-khalifa-port-fujairah-terminals")
NATIONAL_ICAD = ("The National, 20 Sep 2026",
                 "https://www.thenationalnews.com/news/uae/2026/09/20/etihad-rail-launches-direct-cargo-service-between-fujairah-and-abu-dhabi-under-port-partnership/")
GN_HAFEET = ("Gulf News, 16 Sep 2026",
             "https://gulfnews.com/world/gulf/oman/oman-uae-rail-link-to-begin-trial-operations-in-late-2027-1.500676388")
CORRIDORS = [
    {"id": "kfk_jea_road", "label": "Khor Fakkan → Jebel Ali (bonded road)", "from": "khor_fakkan", "to": "jebel_ali",
     "mode": "road", "status": "operational", "status_note": "temporary customs regime; may be amended, suspended or withdrawn",
     "as_of": "2026-03-08", "sources": [TAMIMI]},
    {"id": "fjr_jea_road", "label": "Fujairah → Jebel Ali (bonded road)", "from": "fujairah", "to": "jebel_ali",
     "mode": "road", "status": "operational", "status_note": "temporary customs regime; may be amended, suspended or withdrawn",
     "as_of": "2026-03-08", "sources": [TAMIMI]},
    {"id": "fjr_khl_landbridge", "label": "Fujairah → Khalifa Port / KEZAD (AD Ports land bridge, road + rail)",
     "from": "fujairah", "to": "khalifa_port", "mode": "road+rail", "status": "operational",
     "status_note": "800 trucks plus 4 daily Etihad Rail trips via bonded corridors (as of 16 Apr 2026); bonded rail corridor agreement Oct 2025, no service specification found. KEZAD sits next to Khalifa Port; the last-mile leg is not sourced",
     "as_of": "2026-04-16", "sources": [ADPORTS, KT_RAIL]},
    {"id": "kfk_khl_landbridge", "label": "Khor Fakkan → Khalifa Port (AD Ports land bridge, road)",
     "from": "khor_fakkan", "to": "khalifa_port", "mode": "road", "status": "operational",
     "status_note": "AD Ports lists Fujairah / Khor Fakkan to Khalifa Port, Jebel Ali and Sharjah", "as_of": "2026-04-16",
     "sources": [ADPORTS]},
    {"id": "fjr_icad_rail", "label": "Fujairah Terminals → ICAD (Etihad Rail direct cargo service)",
     "from": "fujairah", "to": "icad", "mode": "rail", "status": "operational",
     "status_note": "launched 20 Sep 2026; customs clearance at ICAD; frequency, TEU per train and transit time not stated",
     "as_of": "2026-09-20", "sources": [NATIONAL_ICAD]},
    {"id": "hafeet_rail", "label": "Hafeet Rail Sohar → UAE network (via Al Buraimi / Al Ain)", "from": "sohar", "to": "icad",
     "mode": "rail", "status": "under_construction",
     "status_note": "40% complete Apr 2026; trials expected Q4 2027; no services. Line joins the UAE network via Al Ain - the ICAD end point here is schematic only",
     "as_of": "2026-09-16", "sources": [GN_HAFEET]},
]


# --------------------------------------------------------------------------- helpers
def download_ne(raw_dir: Path = GEO_RAW_DIR, offline: bool = False) -> dict:
    raw_dir.mkdir(parents=True, exist_ok=True)
    info = {}
    sess = requests.Session()
    sess.headers["User-Agent"] = C.USER_AGENT
    for key, fname in NE_FILES.items():
        path = raw_dir / fname
        url = NE_BASE + fname
        if not path.exists():
            if offline:
                raise FileNotFoundError(f"{rel(path)} missing and offline mode set")
            r = sess.get(url, timeout=180)
            r.raise_for_status()
            tmp = path.with_suffix(".part")
            tmp.write_bytes(r.content)
            tmp.replace(path)
        info[key] = {"url": url, "file": rel(path), "sha256": sha256_file(path), "bytes": path.stat().st_size}
    return info


def _round_coords(obj, dp: int):
    if isinstance(obj, (list, tuple)):
        if obj and isinstance(obj[0], (int, float)):
            return [round(float(v), dp) for v in obj]
        return [_round_coords(o, dp) for o in obj]
    return obj


def clip_features(path: Path, bbox, tol: float, dp: int, keep_props: list[str], min_area: float = 0.0) -> dict:
    with open(path, encoding="utf-8") as fh:
        fc = json.load(fh)
    clip = box(*bbox)
    feats = []
    for f in fc["features"]:
        g = shape(f["geometry"])
        if not g.intersects(clip):
            continue
        g = g.intersection(clip)
        if g.is_empty:
            continue
        g = g.simplify(tol, preserve_topology=True)
        g = shapely.set_precision(g, 10 ** -dp)
        if g.is_empty:
            continue
        if g.geom_type in ("Polygon", "MultiPolygon"):
            if g.area < min_area:
                continue
            if not g.is_valid:
                g = shapely.make_valid(g)
        if g.geom_type == "GeometryCollection":
            parts = [p for p in g.geoms if p.geom_type in ("Polygon", "MultiPolygon", "LineString", "MultiLineString")]
            if not parts:
                continue
            g = shapely.unary_union(parts)
        geom = mapping(g)
        geom = {"type": geom["type"], "coordinates": _round_coords(geom["coordinates"], dp)}
        props = {k: f["properties"].get(k) for k in keep_props if k in f["properties"]}
        feats.append({"type": "Feature", "properties": props, "geometry": geom})
    return {"type": "FeatureCollection", "bbox": list(bbox), "features": feats}


def _haversine_km(lon1, lat1, lon2, lat2) -> float:
    r = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def _searoute_ports() -> dict:
    p = Path(sr.__file__).resolve().parent / "data" / "ports.geojson"
    with open(p, encoding="utf-8") as fh:
        fc = json.load(fh)
    return {f["properties"]["port"]: f["geometry"]["coordinates"] for f in fc["features"]}


def _ne_ports(path: Path) -> dict:
    with open(path, encoding="utf-8") as fh:
        fc = json.load(fh)
    out = {}
    for f in fc["features"]:
        out.setdefault(f["properties"]["name"], f["geometry"]["coordinates"])
    return out


def resolve_places(ne_ports_path: Path) -> list[dict]:
    srp = _searoute_ports()
    nep = _ne_ports(ne_ports_path)
    out = []
    for p in PLACES:
        cand = {}
        if p.get("locode") and p["locode"] in srp:
            cand["searoute"] = srp[p["locode"]]
        if p.get("ne_name") and p["ne_name"] in nep:
            cand["ne"] = nep[p["ne_name"]]
        if "wiki" in p:
            cand["wikipedia"] = [p["wiki"]["lon"], p["wiki"]["lat"]]
        if p["primary"] not in cand:
            raise RuntimeError(f"place {p['id']}: primary source {p['primary']} has no coordinates")
        lon, lat = cand[p["primary"]]
        sources = []
        for k, (clon, clat) in cand.items():
            if k == "searoute":
                s = {"name": SEAROUTE_PORTS_NOTE, "ref": p["locode"], "url": "https://pypi.org/project/searoute"}
            elif k == "ne":
                s = {"name": "Natural Earth ne_10m_ports (public domain)", "ref": p["ne_name"], "url": NE_BASE + NE_FILES["ne_10m_ports"]}
            else:
                s = {"name": "Wikipedia (coordinates transcribed on 27 Nov 2026)", "ref": p["wiki"]["dms"], "url": p["wiki"]["url"]}
            s.update({"lon": round(clon, 5), "lat": round(clat, 5), "used": k == p["primary"],
                      "km_from_used": round(_haversine_km(lon, lat, clon, clat), 1)})
            sources.append(s)
        approx = p["primary"] == "wikipedia"
        rec = {"id": p["id"], "name": p["name"], "kind": p["kind"], "lon": round(lon, 5), "lat": round(lat, 5),
               "approximate": approx, "provenance": "REAL", "sources": sources}
        for k in ("portwatch_id", "locode", "inside_hormuz", "precision"):
            if p.get(k) is not None:
                rec[k] = p[k]
        if approx:
            rec["approximate_note"] = ("Transcribed from Wikipedia via a fetch tool, DMS kept for checking; "
                                       "verify before any measurement use. " + p.get("precision", ""))
        out.append(rec)
    return out


def compute_routes(places: dict) -> list[dict]:
    out = []
    for r in ROUTES:
        o, d = places[r["from"]], places[r["to"]]
        feat = sr.searoute([o["lon"], o["lat"]], [d["lon"], d["lat"]], units="naut",
                           restrictions=list(r["restrictions"]), return_passages=True, append_orig_dest=True)
        passages = sorted(feat.properties.get("traversed_passages") or [])
        nm = float(feat.properties["length"])
        if nm <= 0:
            raise RuntimeError(f"route {r['id']}: no route (length 0)")
        missing = [x for x in r["must"] if x not in passages]
        forbidden = [x for x in r["must_not"] if x in passages]
        if missing or forbidden:
            raise RuntimeError(f"route {r['id']}: passages {passages} missing {missing} forbidden {forbidden}")
        coords = _round_coords(feat.geometry["coordinates"], 3)
        out.append({
            "type": "Feature",
            "properties": {
                "id": r["id"], "label": r["label"], "from": r["from"], "to": r["to"],
                "distance_nm": int(round(nm)), "restrictions": list(r["restrictions"]),
                "traversed_passages": passages,
                "assumed_speed_kn": ASSUMED_SPEED_KN,
                "days_at_assumed_speed": round(nm / ASSUMED_SPEED_KN / 24, 1),
                "provenance": "DERIVED", "speed_provenance": "ASSUMED",
                "note": "schematic geometry, not for navigation",
            },
            "geometry": {"type": "LineString", "coordinates": coords},
        })
    return out


def build_corridors(places: dict) -> list[dict]:
    feats = []
    for c in CORRIDORS:
        a, b = places[c["from"]], places[c["to"]]
        feats.append({
            "type": "Feature",
            "properties": {
                "id": c["id"], "label": c["label"], "from": c["from"], "to": c["to"], "mode": c["mode"],
                "status": c["status"], "status_note": c["status_note"], "as_of": c["as_of"],
                "sources": [{"name": n, "url": u} for n, u in c["sources"]],
                "geometry_kind": "SCHEMATIC", "provenance": "REAL (status) / SCHEMATIC (geometry)",
                "distance_km": None,
                "distance_note": "omitted: no authoritative road/rail distance found in research",
                "note": "SCHEMATIC straight line between endpoints - not the road or rail alignment",
            },
            "geometry": {"type": "LineString", "coordinates": [[a["lon"], a["lat"]], [b["lon"], b["lat"]]]},
        })
    return feats


def build(out_dir: Path = GEO_OUT, offline: bool = False) -> int:
    ne = download_ne(offline=offline)
    raw = {k: DATA_DIR / Path(v["file"]).relative_to("data") for k, v in ne.items()}
    region = clip_features(raw["ne_50m_admin_0_countries"], REGION_BBOX, REGION_TOL, REGION_DP,
                           ["NAME", "ADM0_A3", "ISO_A3"], min_area=0.0005)
    uae_land = clip_features(raw["ne_10m_land"], DETAIL_BBOX, DETAIL_TOL, DETAIL_DP, ["featurecla"], min_area=0.00002)
    uae_borders = clip_features(raw["ne_10m_admin_0_boundary_lines_land"], DETAIL_BBOX, DETAIL_TOL, DETAIL_DP,
                                ["featurecla", "ADM0_LEFT", "ADM0_RIGHT"])
    region_doc = envelope(
        "region", "REAL", GENERATOR, "Natural Earth 1:50m admin-0 countries; 1:10m land and land boundary lines",
        {"region": region, "uae_detail_land": uae_land, "uae_detail_borders": uae_borders},
        notes=["Natural Earth is public domain (" + NE_LICENCE_URL + "). Clipped and simplified "
               f"(region tol {REGION_TOL} deg, detail tol {DETAIL_TOL} deg); for display, not measurement.",
               "Country polygons serve as land/coast for the region view."],
        licence="Public domain (Natural Earth)")
    write_json(out_dir / "region.json", region_doc, max_bytes=REGION_MAX_BYTES)

    places = resolve_places(raw["ne_10m_ports"])
    write_json(out_dir / "places.json", envelope(
        "places", "REAL", GENERATOR, "Natural Earth ne_10m_ports; searoute UN/LOCODE port list; Wikipedia (cited per place)",
        {"places": places},
        notes=["Each place lists every coordinate source found, the one used, and the distance between them.",
               "approximate=true: transcribed from a cited page, district- or zone-level; do not measure from it."]))

    by_id = {p["id"]: p for p in places}
    routes = compute_routes(by_id)
    corridors = build_corridors(by_id)
    via = {f["properties"]["id"]: f["properties"]["distance_nm"] for f in routes}
    write_json(out_dir / "routes.json", envelope(
        "routes", "DERIVED", GENERATOR, f"searoute {getattr(sr, '__version__', '1.6.0')} (offline), Eurostat marnet-based network",
        {"sea_routes": {"type": "FeatureCollection", "features": routes},
         "inland_corridors": {"type": "FeatureCollection", "features": corridors},
         "summary": {"rtm_jea_cape_minus_suez_nm": via["rtm_jea_cape"] - via["rtm_jea_suez"]}},
        notes=["schematic geometry, not for navigation. Distances exclude port approaches and TSS routing.",
               "Restrictions are explicit: the Cape route restricts suez, babalmandab AND panama, because "
               "searoute otherwise falls back to Panama silently.",
               "searoute snaps Khor Fakkan and Fujairah to the same network node; their distances differ only by "
               "the appended final leg to each port's own coordinate.",
               f"days_at_assumed_speed uses an ASSUMED {ASSUMED_SPEED_KN} kn (searoute default 24 kn overstates).",
               "Hormuz restriction makes Jebel Ali / Khalifa unreachable by sea (no detour) - not drawn.",
               "Inland corridors are SCHEMATIC straight lines; status is sourced, distances omitted (unsourced)."]))

    write_json(DATA_DIR / "geo" / "manifest.json", {
        "generated_at": utc_now_iso(), "natural_earth": ne, "licence": "Public domain", "licence_url": NE_LICENCE_URL,
        "searoute_version": getattr(sr, "__version__", "1.6.0")}, max_bytes=None, indent=2)
    print(f"geo: region + {len(places)} places + {len(routes)} routes + {len(corridors)} corridors")
    return 0


def main(argv: list[str] | None = None) -> int:
    offline = "--offline" in (argv if argv is not None else sys.argv[1:])
    return build(offline=offline)


if __name__ == "__main__":
    sys.exit(main())
