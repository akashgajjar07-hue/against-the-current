"""Fetch IMF PortWatch daily chokepoint and port data (ArcGIS FeatureServer).

Usage:
    python -m pipeline.portwatch --since 2019-01-01

Writes data/snapshots/portwatch_<YYYY-MM-DD>/{chokepoints.csv, ports.csv, manifest.json}.
Values are written exactly as returned by the service. Nothing is filled,
interpolated or typed by hand. If the fetch fails, nothing is written except
data/snapshots/NOT_FETCHED.json describing the failure, and the exit code is 2.
"""
from __future__ import annotations

import argparse
import csv
import random
import shutil
import sys
import time
from datetime import date
from pathlib import Path

import requests

from . import constants as C
from .common import SNAPSHOT_DIR, rel, sha256_file, utc_now_iso, utc_today, write_json

TIMEOUT_S = 60
MAX_RETRIES = 5
BACKOFF_BASE_S = 2.0
NOT_FETCHED_FILE = SNAPSHOT_DIR / "NOT_FETCHED.json"


class FetchError(RuntimeError):
    pass


def _session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": C.USER_AGENT, "Accept": "application/json"})
    return s


def _get_json(session: requests.Session, url: str, params: dict) -> dict:
    """GET with retries + exponential backoff. ArcGIS may return HTTP 200 with an
    'error' object, which is treated as a failure too."""
    last = None
    for attempt in range(MAX_RETRIES):
        try:
            r = session.get(url, params=params, timeout=TIMEOUT_S)
            if r.status_code in (429, 500, 502, 503, 504):
                raise FetchError(f"HTTP {r.status_code}")
            if r.status_code == 403:
                # Proxy/firewall refusal or access denied: retrying will not help.
                raise FetchError(f"HTTP 403 Forbidden from {url} (not retried)")
            r.raise_for_status()
            payload = r.json()
            if "error" in payload:
                raise FetchError(f"ArcGIS error: {payload['error']}")
            return payload
        except (requests.RequestException, ValueError, FetchError) as exc:
            last = exc
            msg = str(exc)
            if "403" in msg or "Tunnel connection failed" in msg:
                raise FetchError(msg) from exc
            sleep = BACKOFF_BASE_S * (2 ** attempt) + random.uniform(0, 1)
            print(f"  retry {attempt + 1}/{MAX_RETRIES} after error: {msg} (sleep {sleep:.1f}s)", file=sys.stderr)
            time.sleep(sleep)
    raise FetchError(f"giving up after {MAX_RETRIES} attempts: {last}")


def build_where(ids: list[str], since: str) -> str:
    date.fromisoformat(since)  # validates format
    quoted = ",".join(f"'{i}'" for i in ids)
    return f"portid IN ({quoted}) AND date >= DATE '{since}'"


def fetch_layer(session: requests.Session, layer_key: str, since: str) -> tuple[list[dict], dict]:
    spec = C.LAYERS[layer_key]
    url = spec["url"] + "/query"
    where = build_where(list(spec["ids"]), since)
    out_fields = ",".join(spec["fields"])

    count_payload = _get_json(session, url, {"where": where, "returnCountOnly": "true", "f": "json"})
    expected = int(count_payload.get("count", -1))

    rows: list[dict] = []
    offset = 0
    pages = 0
    while True:
        params = {
            "where": where,
            "outFields": out_fields,
            "orderByFields": "ObjectId ASC",
            "resultOffset": offset,
            "resultRecordCount": C.PAGE_SIZE,
            "returnGeometry": "false",
            "f": "json",
        }
        payload = _get_json(session, url, params)
        feats = payload.get("features", [])
        rows.extend(f.get("attributes", {}) for f in feats)
        pages += 1
        print(f"  {layer_key}: page {pages}, offset {offset}, got {len(feats)} (total {len(rows)})", file=sys.stderr)
        if not feats:
            break
        offset += len(feats)
        if not payload.get("exceededTransferLimit") and len(feats) < C.PAGE_SIZE:
            break
        time.sleep(0.5)  # be polite

    if expected >= 0 and len(rows) != expected:
        raise FetchError(f"{layer_key}: fetched {len(rows)} rows but service count is {expected}")
    if not rows:
        raise FetchError(f"{layer_key}: zero rows returned for where={where!r}")

    query = {"url": url, "where": where, "outFields": out_fields, "orderByFields": "ObjectId ASC",
             "page_size": C.PAGE_SIZE, "pages": pages, "service_count": expected}
    return rows, query


def _normalise_date(v) -> str:
    """DateOnly fields come back as 'YYYY-MM-DD'; older services return epoch ms."""
    if v is None:
        return ""
    if isinstance(v, (int, float)):
        from datetime import datetime, timezone
        return datetime.fromtimestamp(v / 1000, tz=timezone.utc).strftime("%Y-%m-%d")
    return str(v)[:10]


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    missing = [f for f in fields if f not in rows[0]]
    if missing:
        raise FetchError(f"{path.name}: response lacks fields {missing}")
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            r = dict(r)
            r["date"] = _normalise_date(r.get("date"))
            w.writerow(r)


def fetch_snapshot(since: str = C.DEFAULT_SINCE, snapshot_root: Path = SNAPSHOT_DIR) -> Path:
    fetched_at = utc_now_iso()
    snap_date = utc_today()
    final_dir = snapshot_root / f"portwatch_{snap_date}"
    tmp_dir = snapshot_root / f".tmp_portwatch_{snap_date}"
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    tmp_dir.mkdir(parents=True)

    session = _session()
    manifest = {
        "source": "International Monetary Fund, PortWatch (ArcGIS FeatureServer)",
        "fetched_at_utc": fetched_at,
        "snapshot_date": snap_date,
        "since": since,
        "terms": C.PORTWATCH_TERMS_NOTE,
        "attribution": C.PORTWATCH_ATTRIBUTION,
        "licence": C.PORTWATCH_TERMS,
        "transformation_note": C.PORTWATCH_TRANSFORMATION,
        "user_agent": C.USER_AGENT,
        "files": {},
    }
    try:
        for key, spec in C.LAYERS.items():
            rows, query = fetch_layer(session, key, since)
            out = tmp_dir / spec["csv"]
            write_csv(out, rows, spec["fields"])
            dates = sorted(_normalise_date(r.get("date")) for r in rows)
            manifest["files"][spec["csv"]] = {
                "layer": key,
                "query": query,
                "rows": len(rows),
                "series": {pid: sum(1 for r in rows if r.get("portid") == pid) for pid in spec["ids"]},
                "min_date": dates[0],
                "max_date": dates[-1],
                "sha256": sha256_file(out),
            }
    except Exception:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise
    write_json(tmp_dir / "manifest.json", manifest, max_bytes=None, indent=2)
    if final_dir.exists():
        shutil.rmtree(final_dir)
    tmp_dir.rename(final_dir)
    if NOT_FETCHED_FILE.exists() and snapshot_root == SNAPSHOT_DIR:
        NOT_FETCHED_FILE.unlink()
    return final_dir


def record_not_fetched(error: str, since: str) -> None:
    write_json(NOT_FETCHED_FILE, {
        "status": "NOT_FETCHED",
        "attempted_at_utc": utc_now_iso(),
        "since": since,
        "layers": {k: v["url"] for k, v in C.LAYERS.items()},
        "error": error,
        "note": ("No PortWatch data was written. Run `python -m pipeline.portwatch --since "
                 f"{since}` from a machine with open internet access (or the GitHub Action)."),
    }, max_bytes=None, indent=2)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--since", default=C.DEFAULT_SINCE, help="first date (YYYY-MM-DD)")
    args = ap.parse_args(argv)
    try:
        out = fetch_snapshot(args.since)
    except Exception as exc:  # noqa: BLE001 - any failure means no data
        print(f"PortWatch fetch FAILED: {exc}", file=sys.stderr)
        record_not_fetched(str(exc), args.since)
        print(f"wrote {rel(NOT_FETCHED_FILE)}", file=sys.stderr)
        return 2
    print(f"snapshot written: {rel(out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
