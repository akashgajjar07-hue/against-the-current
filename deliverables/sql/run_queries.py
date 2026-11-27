"""Run the Against the Current DuckDB queries.

- Model queries (m_*.sql) read the CSVs written by export_model_tables.py. Results are SIMULATED for a
  FICTIONAL importer (inputs ASSUMED). They are not savings.
- PortWatch queries (pw_*.sql) read the newest snapshot in data/snapshots/portwatch_*/ whose VALIDATION.json says
  PASS. If no validated snapshot exists they are skipped (correct data or no data: nothing is invented).
  Source: International Monetary Fund, PortWatch, https://portwatch.imf.org (AIS data via the UN Global Platform). Every indicator they compute is DERIVED.

Outputs: deliverables/sql/output/<query>.csv (PortWatch outputs also copied to deliverables/powerbi/data/).
Run:     uv run python deliverables/sql/run_queries.py
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MODEL_DIR = HERE / "model_tables"
QUERIES = HERE / "queries"
OUT = HERE / "output"
PBI = REPO / "deliverables" / "powerbi" / "data"
SNAPSHOTS = REPO / "data" / "snapshots"
ATTRIBUTION = ("Source: International Monetary Fund, PortWatch, https://portwatch.imf.org (AIS data via the UN Global Platform). Computed indicators are DERIVED. "
               "Material transformation: weekly means and 2019–2022 same-ISO-week baselines computed by the author; raw daily values are unaltered.")


def find_snapshot(root: Path = SNAPSHOTS):
    """Newest portwatch_* snapshot with both CSVs and a PASS validation report, else None (with a reason)."""
    if not root.exists():
        return None, f"{root} does not exist"
    reasons = []
    for d in sorted(root.glob("portwatch_*"), reverse=True):
        if not ((d / "chokepoints.csv").exists() and (d / "ports.csv").exists()):
            reasons.append(f"{d.name}: CSVs missing")
            continue
        vpath = d / "VALIDATION.json"
        try:
            status = json.loads(vpath.read_text(encoding="utf-8")).get("status")
        except (OSError, ValueError):
            status = None
        if status != "PASS":
            reasons.append(f"{d.name}: validation status {status!r}")
            continue
        return d, None
    return None, "; ".join(reasons) or "no portwatch_* snapshot directories"


def schema_blocks():
    text = (HERE / "schema.sql").read_text(encoding="utf-8")
    model, pw = text.split("-- @portwatch")
    return model.split("-- @model")[1], pw


def run_sql_script(con, script, **subs):
    for k, v in subs.items():
        script = script.replace("{" + k + "}", Path(v).as_posix())
    for stmt in script.split(";"):
        body = "\n".join(line for line in stmt.splitlines() if not line.strip().startswith("--")).strip()
        if body:
            con.execute(body)


def fmt_table(cols, rows, limit=8):
    rows = rows[:limit]
    cells = [[("" if x is None else (f"{x:,.4f}".rstrip("0").rstrip(".") if isinstance(x, float) else str(x)))
              for x in r] for r in rows]
    w = [max(len(str(c)), *(len(r[i]) for r in cells)) if cells else len(str(c)) for i, c in enumerate(cols)]
    lines = ["  " + " | ".join(str(c).ljust(w[i]) for i, c in enumerate(cols))]
    lines += ["  " + " | ".join(r[i].ljust(w[i]) for i in range(len(cols))) for r in cells]
    return "\n".join(lines)


def run_query(con, path: Path, show=None):
    sql = path.read_text(encoding="utf-8").strip().rstrip(";")
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{path.stem}.csv"
    con.execute(f"COPY ({sql}) TO '{out.as_posix()}' (HEADER, DELIMITER ',')")
    rel = con.execute(sql)
    cols = [d[0] for d in rel.description]
    rows = rel.fetchall()
    print(f"\n== {path.stem}  ({len(rows)} rows -> {out.relative_to(REPO)})")
    if show:
        rows_shown = show(cols, rows)
        print(fmt_table(cols, rows_shown, limit=len(rows_shown)))
    else:
        print(fmt_table(cols, rows))
    return out, cols, rows


def main(snapshot_root: Path = SNAPSHOTS) -> int:
    if not MODEL_DIR.exists() or not any(MODEL_DIR.glob("*.csv")):
        print("model tables missing: run deliverables/sql/export_model_tables.py first", file=sys.stderr)
        return 1
    con = duckdb.connect(":memory:", config={"threads": 4})
    model_ddl, pw_ddl = schema_blocks()
    run_sql_script(con, model_ddl, MODEL_DIR=MODEL_DIR)

    print("Model queries - SIMULATED results for the FICTIONAL importer Meridian Gulf Trading LLC (inputs ASSUMED). "
          "Not savings.")
    for q in sorted(QUERIES.glob("m_*.sql")):
        run_query(con, q)

    snap, why = find_snapshot(snapshot_root)
    pw_queries = sorted(QUERIES.glob("pw_*.sql"))
    if snap is None:
        print(f"\nPortWatch queries SKIPPED (no validated snapshot: {why}). No data is shown rather than invented.")
        return 0
    run_sql_script(con, pw_ddl, SNAPSHOT_DIR=snap)
    print(f"\nPortWatch queries - snapshot {snap.relative_to(REPO)} (validation PASS). {ATTRIBUTION}")
    PBI.mkdir(parents=True, exist_ok=True)
    for q in pw_queries:
        if q.stem.startswith("pw_01"):
            def show(cols, rows):  # latest 4 complete weeks per chokepoint
                by = {}
                for r in rows:
                    by.setdefault(r[0], []).append(r)
                return [r for v in by.values() for r in v[-4:]]
        elif q.stem.startswith("pw_03"):
            def show(cols, rows):
                return rows[-6:]
        else:
            def show(cols, rows):
                return rows[-12:]
        out, _, _ = run_query(con, q, show=show)
        shutil.copy2(out, PBI / out.name)
    print(f"\n{ATTRIBUTION}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
