"""Orchestrate the data pipeline.

    python -m pipeline.run            # validate -> build_signal -> build_geo -> build_evidence
    python -m pipeline.run --fetch    # fetch PortWatch first
    python -m pipeline.run --offline-geo   # use cached Natural Earth files only

Exit codes:
    0  everything built; signal is OK *or* NOT_FETCHED (no snapshot: null files written)
    1  validation failed (signal files written as VALIDATION_FAILED nulls) or a build step failed
    2  --fetch was requested and the fetch failed (NOT_FETCHED files written; other steps still run)
"""
from __future__ import annotations

import argparse
import sys
import traceback

from . import build_evidence, build_geo, build_signal, portwatch, validate
from . import constants as C
from .common import utc_now_iso
from .snapshot import latest_snapshot


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Against the Current data pipeline")
    ap.add_argument("--fetch", action="store_true", help="fetch a fresh PortWatch snapshot first")
    ap.add_argument("--since", default=C.DEFAULT_SINCE)
    ap.add_argument("--offline-geo", action="store_true", help="do not download Natural Earth (use cache)")
    args = ap.parse_args(argv)

    print(f"[run] start {utc_now_iso()}")
    fetch_failed = False
    if args.fetch:
        rc = portwatch.main(["--since", args.since])
        fetch_failed = rc != 0
        print(f"[run] fetch rc={rc}")

    snap = latest_snapshot()
    validation_failed = False
    if snap is not None:
        rep = validate.validate_snapshot(snap, since=args.since)
        validation_failed = rep["status"] != "PASS"
        print(f"[run] validate {rep['snapshot']}: {rep['status']} ({rep['n_fail']} fail, {rep['n_warn']} warn)")
        for r in rep["checks"]:
            if r["status"] != "PASS":
                print(f"      [{r['status']}] {r['check']}: {r['detail']}")
    else:
        print("[run] validate: no snapshot (NOT_FETCHED)")

    step_failed = False
    for name, fn in (("build_signal", build_signal.build), ("build_geo", lambda: build_geo.build(offline=args.offline_geo)),
                     ("build_evidence", build_evidence.build)):
        try:
            rc = fn()
        except Exception:  # noqa: BLE001
            traceback.print_exc()
            rc = 1
        print(f"[run] {name} rc={rc}")
        if rc != 0 and not (name == "build_signal" and validation_failed):
            step_failed = True

    if validation_failed or step_failed:
        return 1
    if fetch_failed:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
