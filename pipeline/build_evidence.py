"""Build site/data/evidence/{events.json, sources.json} from data/evidence/events.yaml.

Exit 1 if any event breaks the rules (missing URL/date, summary > 30 words, ...).
"""
from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import yaml

from . import constants as C
from .common import EVIDENCE_OUT, EVIDENCE_SRC_DIR, envelope, rel, write_json

EVENTS_YAML = EVIDENCE_SRC_DIR / "events.yaml"
CONFIDENCE = {"verified", "secondary", "unverified"}
PRECISION = {"day", "week", "month", "quarter"}
CATEGORIES = {"red_sea", "hormuz", "panama", "uae_corridor", "context"}
REQUIRED = ["id", "date", "date_precision", "category", "title", "summary",
            "source_name", "source_url", "published", "confidence", "series"]
MAX_WORDS = 30
GENERATOR = "pipeline/build_evidence.py"


def _iso(v) -> str | None:
    if v is None:
        return None
    if isinstance(v, date):
        return v.isoformat()
    date.fromisoformat(str(v))
    return str(v)


def load_events(path: Path = EVENTS_YAML) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        doc = yaml.safe_load(fh)
    return doc["events"]


def check_events(events: list[dict]) -> list[str]:
    errs: list[str] = []
    seen = set()
    valid_series = set(C.CHOKEPOINTS) | set(C.PORTS)
    for i, e in enumerate(events):
        eid = e.get("id", f"#{i}")
        for k in REQUIRED:
            if k not in e:
                errs.append(f"{eid}: missing {k}")
        if eid in seen:
            errs.append(f"{eid}: duplicate id")
        seen.add(eid)
        try:
            _iso(e.get("date"))
            if e.get("date") is None:
                errs.append(f"{eid}: date is null")
            _iso(e.get("published"))
        except (ValueError, TypeError):
            errs.append(f"{eid}: bad date/published")
        url = str(e.get("source_url") or "")
        if not url.startswith("https://"):
            errs.append(f"{eid}: source_url must be https")
        n_words = len(str(e.get("summary", "")).split())
        if n_words > MAX_WORDS:
            errs.append(f"{eid}: summary has {n_words} words (> {MAX_WORDS})")
        if e.get("confidence") not in CONFIDENCE:
            errs.append(f"{eid}: confidence {e.get('confidence')!r}")
        if e.get("date_precision") not in PRECISION:
            errs.append(f"{eid}: date_precision {e.get('date_precision')!r}")
        if e.get("category") not in CATEGORIES:
            errs.append(f"{eid}: category {e.get('category')!r}")
        bad = [s for s in e.get("series") or [] if s not in valid_series]
        if bad:
            errs.append(f"{eid}: unknown series {bad}")
    for h in C.HOLDOUTS:
        if h["event_id"] not in seen:
            errs.append(f"holdout {h['id']}: event {h['event_id']} not in events.yaml")
    return errs


def build(out_dir: Path = EVIDENCE_OUT, src: Path = EVENTS_YAML) -> int:
    events = load_events(src)
    errs = check_events(events)
    if errs:
        for e in errs:
            print(f"[FAIL] {e}", file=sys.stderr)
        return 1
    rows = []
    for e in events:
        r = {k: e.get(k) for k in REQUIRED}
        r["date"] = _iso(e["date"])
        r["published"] = _iso(e.get("published"))
        for opt in ("conflict", "note", "holdout", "alt_source_name", "alt_source_url", "research_ref"):
            if e.get(opt):
                r[opt] = e[opt]
        if e.get("figure"):  # optional structured figure quoted from the cited source (REAL, sourced; not PortWatch)
            r["figure"] = {k: (_iso(v) if k.endswith("date") else v) for k, v in e["figure"].items()}
        rows.append(r)
    rows.sort(key=lambda r: (r["date"], r["id"]))

    sources: dict[str, dict] = {}
    for r in rows:
        for name_key, url_key in (("source_name", "source_url"), ("alt_source_name", "alt_source_url")):
            url = r.get(url_key)
            if not url:
                continue
            s = sources.setdefault(url, {"url": url, "name": r[name_key], "published": [],
                                         "confidence": r["confidence"] if url_key == "source_url" else "unverified",
                                         "events": []})
            s["events"].append(r["id"])
            if url_key == "source_url" and r["published"] and r["published"] not in s["published"]:
                s["published"].append(r["published"])
    src_rows = sorted(sources.values(), key=lambda s: s["name"])

    counts = {c: sum(r["confidence"] == c for r in rows) for c in sorted(CONFIDENCE)}
    notes = [
        "Every event is taken from the project research notes (accessed 27 Nov 2026); none added beyond them.",
        "Summaries are paraphrased (<= 30 words). Wikipedia, vendor and forwarder sources are 'secondary': verify before quoting.",
        "Where sources disagree the event carries a 'conflict' note; both figures are kept.",
        "date_precision tells how exact the event date is; 'published' is null when the page shows no date.",
    ]
    write_json(out_dir / "events.json", envelope(
        "events", "REAL", GENERATOR, f"{rel(src)} (curated from research/notes)",
        {"events": rows, "counts": {"total": len(rows), **counts}}, notes=notes))
    write_json(out_dir / "sources.json", envelope(
        "sources", "REAL", GENERATOR, f"{rel(src)}",
        {"sources": src_rows, "count": len(src_rows),
         "datasets": [
             {"name": "International Monetary Fund, PortWatch (Daily_Chokepoints_Data, Daily_Ports_Data)", "url": "https://portwatch.imf.org/",
              "endpoint": C.ARCGIS_BASE, "attribution": C.PORTWATCH_ATTRIBUTION,
              "transformation": C.PORTWATCH_TRANSFORMATION, "terms": C.PORTWATCH_TERMS_NOTE,
              "terms_url": C.PORTWATCH_TERMS_URL},
             {"name": "Natural Earth", "url": "https://www.naturalearthdata.com/",
              "repo": "https://github.com/nvkelso/natural-earth-vector", "terms": "Public domain"},
             {"name": "searoute 1.6.0 (Python)", "url": "https://pypi.org/project/searoute",
              "terms": "Apache-2.0; network derived from Eurostat SeaRoute / ORNL CTA shipping lanes; not for navigation"},
         ]},
        notes=["Source register for events.json plus the datasets used by the signal and geo layers."]))
    print(f"evidence: {len(rows)} events, {len(src_rows)} sources")
    return 0


def main() -> int:
    return build()


if __name__ == "__main__":
    sys.exit(main())
