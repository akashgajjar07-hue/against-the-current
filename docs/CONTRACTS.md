# Against the Current — build contracts (read before writing any file)

Repo root: `/home/claude/atc` (on Akash's Mac it will be the repo root; **never hard-code absolute paths** — resolve from `Path(__file__)` / repo root).
Owner GitHub: `akashgajjar07-hue`; repo `against-the-current`; Pages URL `https://akashgajjar07-hue.github.io/against-the-current/`.

## 1. Ownership (parallel agents must not write outside their area)
| Area | Owner |
|---|---|
| `engine/`, `tests/test_engine*.py`, `protocol/`, `site/data/model/`, `pyproject.toml` | Engine agent |
| `pipeline/`, `data/`, `tests/test_pipeline*.py`, `site/data/signal/`, `site/data/geo/`, `site/data/evidence/` | Data agent |
| `site/assets/css/tokens.css`, `site/assets/css/base.css`, `site/assets/fonts/`, `site/assets/img/`, `docs/design-system.md`, `design/` | Design agent |
| `site/index.html`, `site/assets/js/`, `site/assets/css/site.css`, `site/*.html` | Site agent (later) |
| `deliverables/` | Deliverables agent (later) |
| `research/` | read-only for everyone |
Only the Engine agent runs `git commit` (protocol freeze). Others never touch git.

## 2. Provenance (mandatory everywhere)
Every value shown on the site is one of: `REAL` (directly observed, sourced), `DERIVED` (computed from REAL), `ASSUMED` (documented modelling assumption), `SIMULATED` (model output). Never present SIMULATED as observed. The importer ("Meridian Gulf Trading LLC" — **fictional**, KEZAD, Abu Dhabi) and all its containers, SKUs, costs and capacities are ASSUMED; its outcomes SIMULATED.

## 3. JSON envelope (every file in `site/data/**`)
```json
{ "meta": { "id": "frontier", "provenance": "SIMULATED", "generated_at": "ISO-8601 UTC",
            "generator": "engine/atc/export.py", "source": "text or URL", "notes": ["..."],
            "protocol_sha256": "only for model outputs" },
  "data": { } }
```
Numbers: costs in AED rounded to whole AED; rates as 0–1 floats with 4 dp; dates `YYYY-MM-DD`. Keep each file < 500 KB.

## 4. Model files (Engine agent → `site/data/model/`)
- `cases.json` — inputs for Case A (reproduction: 3 SKUs, K1–K5, exactly as `research/original/case.py`) and Case B (flagship: Case A + eligibility states + K6 inside Gulf (E4, no decision) + K7 carrier-imposed Khor Fakkan discharge (E3, consumes a truck slot)). Per container: id, carrier, vessel, eligibility state E0–E5, contents {sku: units}, options allowed. Per SKU: name, weekly demand, on-hand, unit value, penalty, holding, air kg/unit.
- `policies.json` — per case: list of policies {id, label, family: "rule"|"optimiser"|"reference", description, decided_under, route {Kx: "WAIT"|"KF"}, air {sku: int units}}.
- `results_base.json` — per case per policy: mean, sd, p50, var95, cvar95, fill, fill_by_sku, short_unit_weeks, spend, paired diff vs P2 and vs P2+ with 95% CI half-width and p_better; deterministic weekly inventory trajectory per SKU (8 weeks) for the plan dates.
- `frontier.json` — refusal frontier: for refusal model ∈ {"independent","correlated"} and q ∈ {0,0.1,…,1.0}: re-optimised P5r(q) policy, P6r(q) policy, and evaluated mean/cvar95/fill for P2, P2+, P5 (fixed, decided at q=0), P5r(q), P6r(q); paired diff P5r(q) − best_heuristic(q) with CI; label ∈ {"optimiser_material","no_material_difference","heuristic_better"}; crossover q* per model.
- `acceptance.json` — v1 criteria (as published, for P5/P6) and v2 criteria (pre-registered in protocol) for P5, P6, P5r(0.3), P6r(0.3); each criterion pass/fail with the numbers used.
- `economics.json` — separated experiments E-A acquisition only, E-B terminal backlog only, E-C PO-replacement fraction φ ∈ {0,0.5,1}, E-D residual value r ∈ {0,0.5,1}, E-E combined; for each: re-optimised policy, air units, metrics, whether the diversion set changed.
- `domino.json` — for Case B: the 10 Domino stages; each stage {n, title, provenance, value, unit, formula_text, inputs:[{name,value,provenance,source}], explanation}. Stage 1–2 are REAL/DERIVED placeholders that the site fills from `site/data/signal/*` (give keys to read), stages 3+ SIMULATED from the model.
- `convergence.json`, `stress.json`, `sensitivity.json` (penalty scaling) — as computed.

## 5. Signal/geo/evidence files (Data agent)
- `site/data/signal/chokepoints_daily.json` — `data.series[]` {portid, name, rows:[{date, n_total, n_container, n_tanker, capacity_total}] }; plus `weekly` 7-day trailing means. REAL (IMF PortWatch). If the snapshot is absent, file must contain `"data": null` and `meta.status: "NOT_FETCHED"` — the site renders a NO DATA state, never invented numbers.
- `site/data/signal/ports_daily.json` — same for Jebel Ali (port744), Khalifa (port2025), Fujairah (port362), Khor Fakkan (port561): portcalls, portcalls_container, import, export (whatever fields exist).
- `site/data/signal/detection.json` — DERIVED: robust-z alerts (trailing, causal) + retrospective PELT change points, with the five dates {event, observation, availability(=snapshot fetch date unless history known), detection, decision}.
- `site/data/signal/freshness.json` — latest observation date per series, fetch timestamp, lag days.
- `site/data/geo/region.json` — GeoJSON land/coast for bbox lon 30–80, lat 0–35 (Natural Earth 50m, simplified), plus UAE detail (10m) as separate feature collection.
- `site/data/geo/places.json` — ports, KEZAD, ICAD, Etihad Rail freight points with lon/lat + source.
- `site/data/geo/routes.json` — searoute LineStrings (Rotterdam→Jebel Ali via Suez / via Cape; Shanghai→Jebel Ali via Hormuz; Shanghai→Khor Fakkan; Shanghai→Fujairah), nm distances, provenance DERIVED, note "schematic, not for navigation". Inland corridors as schematic straight/curved lines labelled SCHEMATIC.
- `site/data/evidence/events.json` — dated, sourced event timeline (each event: date, title, summary ≤ 30 words in own words, source_url, source_name, published, confidence ∈ {verified, secondary, unverified}).
- `site/data/evidence/sources.json` — source register.

## 6. Design tokens (Design agent → `site/assets/css/tokens.css`; names fixed)
Brand: `--c-orange:#FF5A1F; --c-graphite:#181C20; --c-concrete:#F4F2EC; --c-steel:#A7B8C2; --c-porcelain:#FFFFFF; --c-burnt:#A8320B;`
Status (never brand orange): `--s-normal:#5E7686; --s-watch:#E8B931; --s-disrupted:#7A1F5C; --s-recovered:#1F6FB2;`
Rules (computed contrast): orange text on concrete FAILS (2.79:1) → text accents use `--c-burnt`; orange buttons use graphite labels; steel only on graphite or as fill; 1px graphite hairline where concrete meets porcelain.
Fonts: `--f-display:"Barlow Condensed"` (600/700, ≥28px only), `--f-body:"DM Sans"`, `--f-mono:"DM Mono"` (IDs/numbers only). Self-hosted woff2, OFL licence files shipped.
Provenance encoding: REAL solid; DERIVED solid + fine hatch; ASSUMED dotted outline; SIMULATED dashed + cross-hatch + label. Provide CSS classes `.prov-real|.prov-derived|.prov-assumed|.prov-simulated` and SVG `<pattern>` defs file `site/assets/img/patterns.svg`.
Sharp corners (border-radius:0), asymmetric editorial grid, no gradients, no glassmorphism, no dark navy, no teal glow, no robots, no rounded cards.

## 7. Five chapters (site)
00 The Breaking Point · 01 Port Signal · 02 The Domino Effect · 03 Response Lab (Intervention Point → Refusal Frontier → policy comparison → economics) · 04 Evidence Room (method, assumptions, failed experiments, sources, AI explanation evaluation status).
Static site, vanilla ES modules + D3 v7 (vendored, no CDN at runtime), no API keys, GitHub Pages, base path `/against-the-current/` safe (use relative URLs).
