"""Fast tests for deliverables/ (workbook formulas, SQL scripts, memo and docs).

The importer (Meridian Gulf Trading LLC, KEZAD) is FICTIONAL; inputs ASSUMED; outputs SIMULATED.
Run: uv run pytest tests/test_deliverables.py
"""
from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
DELIV = REPO / "deliverables"


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, DELIV / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


bw = _load("atc_build_workbook", "excel/build_workbook.py")
emt = _load("atc_export_model_tables", "sql/export_model_tables.py")
rq = _load("atc_run_queries", "sql/run_queries.py")
bm = _load("atc_build_memo", "memo/build_memo.py")


# ---------------------------------------------------------------- Excel workbook
@pytest.fixture(scope="module")
def workbook(tmp_path_factory):
    path = tmp_path_factory.mktemp("xlsx") / "against-the-current-planning-workbook.xlsx"
    info = bw.build(path)
    return info, bw.verify(info)


def test_workbook_checks_evaluate_to_engine_totals(workbook):
    _, res = workbook
    assert res["overall"] == "ALL PASS"
    assert round(res["P0"]) == 202220
    assert round(res["P4"]) == 50644


def test_workbook_uses_live_formulas(workbook):
    from openpyxl import load_workbook

    info, _ = workbook
    wb = load_workbook(info["path"])  # formulas, not cached values
    cost, checks, inv = wb["Cost"], wb["Checks"], wb["Inventory"]
    tot = info["cost_row"]["Total plan cost AED"]
    for pid in ("P0", "P4", "YOUR", "SOLVER"):
        assert str(cost[f"{info['cost_col'][pid]}{tot}"].value).startswith("=")
    for row, _, _ in info["checks"]:
        assert str(checks[f"C{row}"].value).startswith("=")
        assert str(checks[f"F{row}"].value).startswith("=")
    formulas = [c.value for r in inv.iter_rows() for c in r if isinstance(c.value, str) and c.value.startswith("=")]
    assert len(formulas) > 1000
    # the computed totals are never typed into the formula cells
    assert "202220" not in str(cost[f"{info['cost_col']['P0']}{tot}"].value)
    assert "50644" not in str(cost[f"{info['cost_col']['P4']}{tot}"].value)
    assert "WAIT_COST" in wb.defined_names and "KF_CAP" in wb.defined_names


def test_p4_plan_definition(workbook):
    from openpyxl import load_workbook

    info, _ = workbook
    ws = load_workbook(info["path"])["Plan"]
    col = next(c for c in ws[5] if c.value == "P4").column_letter
    routes = {ws[f"A{r}"].value: ws[f"{col}{r}"].value for r in range(9, 14)}
    assert routes == {"K1": "KF", "K2": "WAIT", "K3": "KF", "K4": "KF", "K5": "WAIT"}
    assert ws[f"{col}15"].value == 100  # drill air units


# ---------------------------------------------------------------- SQL
def test_sql_scripts_run(capsys):
    assert emt.main() == 0
    assert rq.main() == 0
    out = capsys.readouterr().out
    for name in ("m_04_policy_ranking", "m_05_frontier_crossover"):
        assert (DELIV / "sql" / "output" / f"{name}.csv").exists()
    assert (DELIV / "powerbi" / "data" / "fact_results.csv").exists()
    if rq.find_snapshot()[0] is not None:
        assert "Source: International Monetary Fund, PortWatch, https://portwatch.imf.org (AIS data via the UN Global Platform)" in out
        head = (DELIV / "sql" / "output" / "pw_01_weekly_transits_yoy.csv").read_text().splitlines()[0]
        assert "baseline_2019_2022" in head and "provenance" in head


def test_portwatch_queries_skip_without_snapshot(tmp_path, capsys):
    emt.main()
    assert rq.main(snapshot_root=tmp_path / "missing") == 0
    assert "PortWatch queries SKIPPED" in capsys.readouterr().out


# ---------------------------------------------------------------- memo and docs
def test_memo_exists_two_pages_and_current():
    md = DELIV / "memo" / "management-memo.md"
    pdf = DELIV / "memo" / "management-memo.pdf"
    assert md.exists() and pdf.exists()
    assert bm.pdf_pages(pdf) == 2
    assert md.read_text(encoding="utf-8") == bm.memo_md(bm.facts()), "memo is stale: run build_memo.py"


@pytest.mark.parametrize("rel", ["memo/management-memo.md", "docs/interview-guide.md", "docs/linkedin-draft.md"])
def test_quoted_numbers_match_results_md(rel):
    text = (DELIV / rel).read_text(encoding="utf-8")
    assert bm.unmatched_numbers(text) == []


def test_contributions_has_todo_fields_only():
    text = (DELIV / "docs" / "contributions.md").read_text(encoding="utf-8")
    assert text.count("TODO(Akash)") >= 10


def test_linkedin_is_unpublished_draft():
    text = (DELIV / "docs" / "linkedin-draft.md").read_text(encoding="utf-8")
    assert "NOT PUBLISHED" in text


def test_outreach_asks_refusal_first():
    text = (DELIV / "docs" / "practitioner-outreach.md").read_text(encoding="utf-8").lower()
    first_q = text.index("first question")
    assert "change a box's" in text[first_q:first_q + 400] and "refused" in text[first_q:first_q + 400]
    assert text.index("refus") < text.index("truck")


def _deliverable_texts():
    for p in DELIV.rglob("*"):
        if p.suffix in {".md", ".py", ".sql", ".html"} and "__pycache__" not in p.parts:
            yield p, p.read_text(encoding="utf-8")


def test_every_document_states_fictional_and_provenance():
    for p, text in _deliverable_texts():
        if p.suffix in {".md", ".html"}:
            assert "FICTIONAL" in text.upper(), p
            assert ("SIMULATED" in text or "DERIVED" in text), p


def test_no_savings_claims():
    neg = re.compile(r"\b(not|no|never|nothing|none|nor)\b", re.I)
    for p, text in _deliverable_texts():
        for m in re.finditer(r"\bsavings\b|\bcost[- ]saving", text, re.I):
            before = text[max(0, m.start() - 70):m.start()]
            assert neg.search(before), f"{p.relative_to(REPO)}: un-negated 'saving' near: {before!r}"
