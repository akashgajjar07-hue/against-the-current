# Deliverables specification (used only if deliverables/ is incomplete)
All importer data ASSUMED/SIMULATED (fictional Meridian Gulf Trading LLC, KEZAD) — state it on every artefact.
1. `deliverables/excel/build_workbook.py` → `against-the-current-planning-workbook.xlsx`: README, Inputs (Case A, named ranges), Plan (WAIT/KF dropdowns, air units), Inventory (live formulas, 8 weeks; arrivals WAIT=wk6, KF=wk3, AIR=wk2), Cost (formulas), Checks (P0 plan = 202,220; P4 plan = 50,644; slots ≤ 3; air kg ≤ 1,200), Policies (static SIMULATED results), Frontier (table + chart), Solver (instructions). Verify formulas with the `formulas` package (or LibreOffice) — assert 202,220 and 50,644.
2. `deliverables/sql/`: DuckDB schema + queries (weekly transits YoY, disruption episodes vs 2019–2022 same-ISO-week baseline, UAE east vs Gulf coast port-call share, policy ranking, frontier crossover); `export_model_tables.py`, `run_queries.py` (skip PortWatch queries gracefully if no snapshot).
3. `deliverables/powerbi/README.md` (+ CSVs): Windows-only Power BI Desktop; Apple silicon via Windows 11 ARM in Parallels (Sep-2025+ cumulative update) or a Windows PC; star schema, DAX measures, page designs.
4. `deliverables/memo/management-memo.md` (+ PDF): two pages, honest findings incl. failures and refusal dependence; decision rules under uncertainty; limitations.
5. `deliverables/docs/`: interview-guide.md, decision-gap-journal.md. (The personal templates once listed here are kept privately, not in this repository.)
6. `tests/test_deliverables.py`.
