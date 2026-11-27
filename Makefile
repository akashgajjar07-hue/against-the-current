# Against the Current — one-command workflows (macOS / Linux). Requires uv.
.PHONY: setup test reproduce experiments data deliverables serve e2e all
setup:        ; uv sync --all-extras && uv run playwright install chromium
test:         ; uv run pytest tests --ignore=tests/e2e
reproduce:    ; uv run pytest tests/test_engine.py -q
experiments:  ; uv run python -m atc.experiments.run_all          # full Protocol v2 run (~20 min)
data:         ; uv run python -m pipeline.run --fetch             # PortWatch fetch + validate + build site/data/signal
deliverables: ; uv run python deliverables/excel/build_workbook.py && uv run python deliverables/sql/export_model_tables.py && uv run python deliverables/sql/run_queries.py && uv run python deliverables/memo/build_memo.py
serve:        ; uv run python scripts/serve.py 8000
e2e:          ; uv run pytest tests/e2e
all: setup test data deliverables e2e
