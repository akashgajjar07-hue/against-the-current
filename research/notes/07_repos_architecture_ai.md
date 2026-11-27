# Against the Current: existing-portfolio audit, technical architecture, and AI/decision-intelligence design

Scope: (1) inspect Akash Gajjar's three existing portfolio repos so "Against the Current" does not repeat them; (2) choose a static-site technical stack that fits a fanless MacBook Air M4 with 16 GB RAM; (3) decide where AI fits and how to evaluate it, with a secure static-site design and links to the research.

Method note: the repos were shallow-cloned into `/home/claude/repos_probe/` on 2026-11-27 and read statically. None of their code was run. The live sites were checked with WebFetch. WebFetch cannot run JavaScript, so a site showing only its shell or a "Loading…" message is not proof that it is broken.

---

## Part 1: What the existing portfolio already shows (to avoid repeating it)

### Takeaway
The three projects already cover a lot: synthetic-data inventory simulation, reorder-point and safety-stock policy, DuckDB SQL analytics, LightGBM forecasting with prediction intervals and a "trust index", a holdout test scored once, a discrete-event Monte Carlo simulation, greedy marginal-allocation optimisation (Sherbrooke/METRIC style), a d3-geo network map with an AUH hub, Playwright tests, JSON data contracts, decks, and an Excel tool. None of them uses an LLM or GenAI. None uses an LP/MIP solver. None ingests live or recurring public data. None does change-point detection, routing over a real graph, or a vector-tile basemap. Those are the gaps "Against the Current" should fill.

### Cited Findings

**Repo 1: retail-floor-to-planning-desk** ([repo](https://github.com/akashgajjar07-hue/retail-floor-to-planning-desk); [live](https://akashgajjar07-hue.github.io/retail-floor-to-planning-desk/))
- A hypothetical four-store Abu Dhabi fashion retailer. Every store/SKU gets a replenish, transfer, markdown or hold decision. All data is synthetic, from a seeded generator (README).
- Methods: a daily simulation engine (sales = min(demand, stock)); a censored-demand correction using in-stock days only; the safety-stock formula `SS = z·√(L·σd² + d²·σL²)`, which includes lead-time variance; ABC/XYZ classification; service level set as a cost trade-off; a priority rule under a DC capacity limit; a transfer rule; a weekly seasonal sell-through review; robustness checked on five seeds; and a "planted problems" validation table (P1–P5 all "Found") (README).
- Stack: numpy, pandas, scipy, duckdb, pyarrow, matplotlib, openpyxl (requirements.txt). There are 7 SQL files (views, inventory health, ABC/XYZ, censored demand, supplier lead times). Outputs are Parquet and CSV. There is an Excel reorder-point calculator and one single-file dashboard (`docs/index.html`) built from a template by `src/build_site.py`.
- Visual language: light theme (`--bg:#f7f7f5`, blue `--s1:#257de0`, green `--good:#0a7d32`), with a dark-mode variant. It uses system fonts (no webfonts were found in the CSS grep).
- Live site sections: 01 Inventory health, 02 Category & store, 03 Replenishment actions, 04 What-if simulator, then Method & honesty ([live site](https://akashgajjar07-hue.github.io/retail-floor-to-planning-desk/)).
- No CI workflow directory was found.

**Repo 2: forecast-vs-instinct** ([repo](https://github.com/akashgajjar07-hue/forecast-vs-instinct); [live](https://akashgajjar07-hue.github.io/forecast-vs-instinct/))
- Real data: Kaggle Corporación Favorita, 12 stores × 8 families = 96 daily series, 14-day horizon. Raw data is not redistributed; the site shows indexed values only (README).
- Methods:
  - naive, seasonal naive, 28-day moving average and Holt-Winters baselines, plus LightGBM with and without the promo plan;
  - frozen model selection, then a final holdout scored once (6 origins, 8,064 rows);
  - holdout WAPE: LightGBM 12.57 % vs Holt-Winters 17.23 % (README);
  - 80 % prediction intervals (conformal and quantile methods are mentioned in the README/METHODOLOGY);
  - a 0–100 "Forecast Trust Index" for accept/monitor/review triage;
  - honest slice analysis (for example, the moving average beat LightGBM on holiday days) (README).
- Stack: pandas, duckdb 1.1.3, scikit-learn, lightgbm 4.5, statsmodels, plotly 5.24, pytest, playwright 1.49, jsonschema, python-pptx, nbconvert (requirements.txt). There are 14 DuckDB SQL files. JSON outputs carry sha256 hash files. Docs include MODEL_CARD.md, LIMITATIONS.md, METHODOLOGY.md, STUDY_GUIDE.md and DECISIONS.md.
- Frontend: vanilla ES modules (`app.js`, `js/views/*`: overview, arena, explorer, exceptions, scenario_lab, sop, workspace, methodology), a self-hosted Plotly cartesian bundle, and hash routing (`#/overview`).
- Visual language: deep navy `--bg:#01204C`, mint "champion/accept" `#60F0D8`, amber "monitor" `#F5C26B`, pink-red "review" `#FF6B8A`, violet `#6030D8`. Fonts are Unbounded (headings) and Montserrat (body), loaded from fonts.googleapis.com (CSS grep).
- CI (`.github/workflows/ci.yml`): pytest on fixtures, `node --test` for the JS scenario calculator, and JSON validation against the data contract.
- The presentations folder holds a case-study deck (pptx/pdf), a LinkedIn carousel and a demo GIF/webm.

**Repo 3: grounded-no-more** ([repo](https://github.com/akashgajjar07-hue/grounded-no-more); [live](https://akashgajjar07-hue.github.io/grounded-no-more/))
- A fictional "Falcon Hub Airways" with 40 aircraft, 120 part numbers, 7 stations and an AUH hub. It compares four spares policies (P0, P1, P2, I125) on 20 fresh test seeds with common random numbers. All money is in AED. Every value is tagged REAL, DERIVED, ASSUMED or SIMULATED (README).
- Methods:
  - a continuous-time discrete-event simulation (`src/gnm/sim/engine.py`);
  - intermittent-demand forecasting with statsforecast and a Monash comparison (SBA etc.);
  - analytic METRIC-inspired Poisson/Palm availability models (`optim/model.py`);
  - **greedy marginal allocation (Sherbrooke)**, which builds a "Readiness Frontier" of capital vs downtime (`optim/greedy.py`; the file itself says "the greedy path is therefore a HEURISTIC");
  - lever analysis (faster repair vs more spares);
  - an AOG response "lab" with sourcing options.
- Frontend: vanilla ES modules with self-hosted **d3, Observable Plot, topojson-client and world-atlas**. `charts/map.js` draws a d3-geo network map with geodesic arcs from the AUH hub, a radar pulse, a conic projection, a world inset and animated emergency transfers. Views: mission-control, network-positioning, capital-optimiser, aog-response-lab, forecast-lab, parts-intelligence, planner-action-centre, rotable-repair, data-method, glossary, about.
- Visual language: dark "mission control". Midnight `#09131F`, deep steel `#132638`, aero-teal `#22C7B8`, titanium `#B9C8D6`, copper `#C47F52` (capital/baseline), amber `#F5B942`, red `#E76B64` (urgent). Fonts are **Space Grotesk (display), Inter (UI) and IBM Plex Mono (data)**, self-hosted as latin woff2 subsets.
- Measured self-hosted font sizes: IBM Plex Mono latin 400/500/600 are 14.8/15.0/15.7 KB; Space Grotesk 12.8–13.4 KB per weight; Inter 23.7–24.4 KB per weight. Vendor JS: d3 284 KB, Plot 212 KB, world-atlas 176 KB (local `ls`/`du` on the clone). docs/ totals 8.1 MB, and docs/data JSON files run up to 302 KB (frontier.json).
- Tests: about 60 pytest files, including leakage tests, reconciliation tests, and a Playwright e2e suite (keyboard, links, numbers-reconcile-UI, interaction audit). CI runs `pytest -m "not slow and not browser"` (ci.yml).
- The live site says "Models run offline; the site loads exported results", "no third-party scripts", "Not an airline system…", and "built by Akash Gajjar with AI-assisted development" ([live site](https://akashgajjar07-hue.github.io/grounded-no-more/)).
- Unflattering findings are disclosed on purpose. For example, the chosen forecasting method won only 3 of 9 groups, and every plan depends on the emergency routes (README; LIMITATIONS lists 18+ items).

**Cross-repo checks**
- A grep for `openai|anthropic|LLM|gpt-|large language` across .py/.js/.md found no matches in any repo, so GenAI is not yet demonstrated (local grep).
- Solvers: none of the requirements files lists PuLP, HiGHS, OR-Tools or NetworkX (requirements.txt ×3).

### Inferences
- **Already shown, do not repeat as the headline:** inventory policy simulation; safety stock and reorder points; LightGBM forecasting and intervals; Monte Carlo with seeds and CRN; greedy capital allocation; hub-and-spoke map with arcs from AUH; dark mission-control dashboard; accept/monitor/review triage; planted-problem validation; DuckDB SQL query packs; decks and LinkedIn carousels; Excel tools.
- **Genuinely new for "Against the Current":**
  - (a) ingesting real public data on a recurring basis (port calls, chokepoint transits, freight indices) with provenance;
  - (b) a geospatial pipeline using DuckDB spatial or GeoPandas, plus real sea-route geometry (searoute) instead of hand-drawn geodesic arcs;
  - (c) a network graph model in NetworkX: chokepoint removal, then rerouting, then extra days;
  - (d) a true LP/MIP transport or port-diversion optimisation with HiGHS, a step up from greedy heuristics, including shadow prices and duals;
  - (e) change-point detection (ruptures) on transit or delay series;
  - (f) a vector-tile basemap (PMTiles/MapLibre) instead of d3-geo world-atlas;
  - (g) LLM-written disruption or decision briefs, **evaluated against a template baseline**. Evaluating them is the capstone-relevant novelty.
- **Visual-language collision:** IBM Plex Mono is already the data font in grounded-no-more, and that site also uses a dark navy/teal palette. If "Against the Current" uses IBM Plex Mono, give it a clearly different palette, for example sea-chart / Admiralty-style with paper and ink tones, or deep ocean with a signal orange. Barlow Condensed and DM Sans would be new. Also avoid another "AUH hub radar pulse" motif.
- **Weaknesses visible across the portfolio** (avoid repeating or over-correcting):
  - Two of the three projects rest on synthetic worlds the author designed. grounded-no-more admits the generator gives its own forecast a "home advantage" (LIMITATIONS §3).
  - grounded-no-more's P0 baseline was calibrated to a chosen target range, not benchmarked (README "Limits").
  - "Likely ranges" cover simulation randomness only.
  - Retail's +6.1 % net contribution is a simulated outcome.
  - The projects are getting very heavy in documentation and UI: 12 views and about 60 test files in grounded-no-more. A recruiter's 90-second scan may miss the point.
  - "Against the Current" should lead with **real data, a narrower question and a decision brief**, and keep the honesty conventions (provenance tags, limitations, data contract).
- forecast-vs-instinct loads fonts from fonts.googleapis.com while grounded-no-more self-hosts them. The newer project should self-host, matching the stricter pattern.

### Gaps
- None of the dashboards' JavaScript was rendered, so interactive behaviour was not verified. WebFetch has no JS, and forecast-vs-instinct showed only "Loading…".
- METHODOLOGY files were not read in full, so method claims rest on README text and file names.
- Whether the most recent CI runs pass was not checked (no `gh run list`).

---

## Part 2: Technical architecture (MacBook Air M4 16 GB, fanless; GitHub Pages static hosting)

### Takeaway
The simplest reliable stack:
- **Offline:** a Python 3.12 pipeline managed by uv. DuckDB (+ spatial) does ingest/SQL over Parquet. Polars is optional; pandas is enough at this scale. searoute and NetworkX handle routing. HiGHS (via highspy, or PuLP calling HiGHS) handles LP/MIP. ruptures handles change points.
- **Online:** precomputed, size-capped JSON (plus a few small Parquet/GeoJSON files) served from GitHub Pages to a **vanilla ES-module + D3 + MapLibre GL** frontend with a **self-hosted, region-clipped PMTiles basemap**.
- Skip DuckDB-WASM by default. GitHub Pages cannot set the COOP/COEP headers needed for threaded WASM, and precomputed scenarios are smaller and testable.
- Rough effort: 90–160 focused hours (60–110 for an MVP).

### Cited Findings

**Hosting constraints**
- GitHub Pages: published sites can be at most 1 GB; soft limit of 100 GB/month bandwidth; soft limit of 10 builds per hour (which does not apply to custom GitHub Actions workflows); deployments time out after 10 minutes ([GitHub Docs: Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)). The page says nothing about custom headers.

**DuckDB-WASM**
- The `threads` bundle needs Wasm SIMD, threads and a cross-origin isolated page, which means serving `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: require-corp`.
- Without those headers, `selectBundle` falls back to the single-threaded `base` bundle.
- The worker must be same-origin, which is why the docs wrap CDN workers in a Blob.
- The old `mvp` bundle was removed.
- Source: [DuckDB docs: Wasm instantiation](https://duckdb.org/docs/2.0/clients/wasm/instantiation.html). The docs give no bundle sizes.
- The DuckDB-Wasm design is described in the [DuckDB-Wasm blog post](https://duckdb.org/2021/10/29/duckdb-wasm.html) and the [VLDB paper](https://www.vldb.org/pvldb/vol15/p3574-kohn.pdf). Neither was fetched.

**DuckDB spatial**
- Installed with `INSTALL spatial; LOAD spatial;`. It is **not autoloadable**. Docs cover a Geometry type, Geometry functions, R-tree indexes and GDAL integration ([DuckDB spatial overview](https://duckdb.org/docs/2.0/core_extensions/spatial/overview.html)).

**PMTiles / Protomaps**
- PMTiles is "designed to be read directly in the browser by the MapLibre GL renderer". Register the `pmtiles` protocol, then use a `pmtiles://` source URL; minzoom and maxzoom are derived automatically. Protomaps is released under BSD and ODbL licences ([Protomaps docs: PMTiles in MapLibre](https://docs.protomaps.com/pmtiles/maplibre)).
- A practical static-hosting write-up is [Simon Willison's TIL](https://til.simonwillison.net/gis/pmtiles) (not fetched in detail).
- The [PMTiles repo](https://github.com/protomaps/PMTiles) hosts the CLI, including region `extract`. The CLI page was not fetched, so check its flags.

**searoute**
- Python `searoute` 1.6.0 (released 17 May 2026 per PyPI) is Apache-2.0. It gives the shortest sea route as a GeoJSON LineString with `length` and `duration_hours` (default 24 kn).
- Its `restrictions` list includes `babalmandab, bosporus, gibraltar, suez, panama, ormuz, northwest, malacca, sunda, chili, south_africa`, so Red Sea, Suez and Hormuz closures can be modelled directly.
- It uses a networkx (default) or igraph backend.
- Port parameters include `include_ports`, `country_pol` and `country_pod`.
- It is explicitly "Not for routing purposes!", that is, visualisation only.
- Source: [PyPI: searoute](https://pypi.org/project/searoute).
- The upstream Eurostat SeaRoute (Java, EUPL-1.2) network is based on the Oak Ridge National Labs CTA Global Shipping Lane Network (2000), enriched with AIS-based European lines. Resolutions run from 5 km to 100 km ([eurostat/searoute](https://github.com/eurostat/searoute)).

**Solvers and analysis libraries**
- HiGHS via `highspy` 1.16.0 (released 11 Nov 2026) is MIT-licensed and solves LP, convex QP and MIP ([PyPI: highspy](https://pypi.org/project/highspy/)).
- `ruptures` does offline change-point detection with Dynp, Pelt, KernelCPD, Binseg, BottomUp and Window. It is BSD-2-Clause. Cite Truong, Oudre & Vayatis, *Signal Processing* 167 (2020) 107299 ([ruptures docs](https://centre-borelli.github.io/ruptures-docs/)).

**Fonts**
- Self-hosted latin woff2 subsets of IBM Plex Mono run about 15 KB per weight (measured in the grounded-no-more vendor folder).
- Barlow is "a slightly rounded, low-contrast, grotesk type family" ([Google Fonts specimen](https://fonts.google.com/specimen/Barlow%2BCondensed/about); the licence text did not render in the fetch).
- IBM Plex Mono specimen: [Google Fonts](https://fonts.google.com/specimen/IBM+Plex+Mono/about).

**Existing repo patterns to reuse**
- grounded-no-more already vendors JS and fonts locally, runs Playwright e2e tests, and uses pytest markers (`slow`, `browser`).
- forecast-vs-instinct CI validates exported JSON against a schema.

### Inferences (recommendations; not externally verified unless cited above)

**Offline stack (on the Mac)**
- **Environment:** `uv` with `pyproject.toml` and a committed `uv.lock`, Python 3.12, so local and CI match. Conda is not needed: every library has arm64 wheels as far as known, but verify spatial/GDAL wheels on first install.
- **Data:**
  - raw downloads go to `data/raw/` (gitignored, with a sha256 manifest and fetch date);
  - cleaned data is stored as **zstd-compressed Parquet** in `data/clean/`;
  - DuckDB is the query engine. Set `SET memory_limit='4GB'; SET threads=4;` and a `temp_directory` so the fanless Air with other projects running never swaps.
  - Pandas or Polars only for final small frames. Polars adds a second dataframe dialect with little gain at this scale, so skip it unless a step really exceeds pandas.
- **Geo:**
  - Prefer DuckDB spatial for point-in-polygon work (port polygons, chokepoint boxes) over Parquet.
  - Use GeoPandas/shapely only where needed (simplifying geometry with `simplify`, writing GeoJSON). This keeps GDAL/pyogrio dependency pain to one place.
- **Network:**
  - searoute builds origin-to-UAE-port routes under restriction sets (baseline, `babalmandab+suez`, `ormuz`). Cache every result as GeoJSON keyed by (origin, port, restrictions).
  - NetworkX handles the inland leg: Khalifa, Jebel Ali and Fujairah/Khor Fakkan to DC nodes. It is small enough to stay in memory.
- **Optimisation:** a transport/diversion LP or MIP, written in PuLP with the HiGHS backend or directly in highspy. HiGHS is MIT-licensed and needs no licence server, unlike Gurobi. OR-Tools is heavier and not needed unless vehicle routing is in scope. Export duals and reduced costs, because they make the decision brief explainable.
- **Change points:** ruptures Pelt or Binseg on weekly transit, wait-time or freight-index series. Report the penalty and sensitivity: change-point outputs are very sensitive to the penalty value.
- **Concurrency:**
  - Cap joblib/multiprocessing at **4 workers**, and set `OMP_NUM_THREADS=4` / `POLARS_MAX_THREADS=4`.
  - Run scenario sweeps in chunks that write Parquet per chunk, so the run can resume.
  - Expect thermal throttling on a fanless M4 under long all-core loads. Use short bursts and cache hard. This is a general property of fanless laptops, not measured here.
- **Disk:** keep raw plus processed data under about 5–10 GB. AIS-scale data is the main risk: do not pull raw global AIS. Use aggregated public port-call or transit counts instead.

**Frontend (static)**
- **Recommended:** vanilla ES modules + D3 (charts) + **MapLibre GL JS** (map) + `pmtiles` protocol, all vendored locally (no CDN, matching the "no third-party scripts" stance).
- Svelte/Vite adds a build step and component ergonomics. It is worth it only if the UI exceeds about 6 views with shared state. React is overkill for this static, read-only dashboard and adds bundle weight.
- If a build step is wanted anyway, Vite + vanilla JS gives bundling and hashing with no framework.
- **Basemap:**
  - Use a self-hosted PMTiles extract clipped to roughly the Indian Ocean / Arabian Peninsula / Red Sea / Mediterranean box at low zoom (z0–z6). This should be a few MB to tens of MB, depending on bbox and maxzoom; extract and measure, since the size is not verified.
  - MapLibre demo tiles are a no-key fallback but are meant for demos. Their terms and uptime were not verified.
  - Attribution "© OpenStreetMap contributors" plus Protomaps is required under ODbL.
  - Alternative with no tiles at all: Natural Earth GeoJSON rendered in MapLibre as a vector source (smallest and most robust; no streets needed for an ocean-scale story).
- **DuckDB-WASM vs precomputed data:**
  - Precompute every scenario combination into JSON/Parquet, each file at most about 300–500 KB gzipped, with total `docs/data` under 10–20 MB. This mirrors grounded-no-more's largest file of 302 KB.
  - DuckDB-WASM runs only single-threaded on GitHub Pages because COOP/COEP cannot be set there (see the citation above). It adds a large WASM download (size not verified) and a harder test surface.
  - Optional "SQL explorer" tab: load DuckDB-WASM lazily, only on that tab, so a recruiter sees live SQL over a small Parquet file. This is a stretch goal.
- **Assets:**
  - Fonts: self-host woff2 latin subsets. Barlow Condensed for display (2 weights), DM Sans for UI (2–3 weights, or one variable file), IBM Plex Mono for data (1–2 weights). Expect about 15–25 KB per static weight (based on the measured Plex/Inter subsets above). Use `font-display: swap` and preload only the two critical files.
  - Licences: Barlow, DM Sans and IBM Plex are all SIL OFL 1.1 per their Google Fonts pages and upstream repos. This is from general knowledge; the fetch did not render the licence text. Ship each `OFL.txt` in `vendor/fonts/*/` and list them in THIRD_PARTY_LICENSES.md, as grounded-no-more does.
  - Images: WebP/AVIF, plus an og-image.
  - Geometry: simplify GeoJSON to about 1–5 km tolerance and quantise coordinates to 4–5 decimals.
- **Testing:**
  - Playwright (Python, Chromium only, to save disk) for a smoke test of each view, map load (wait for the `idle` event), a numbers-reconcile check (UI values equal the JSON), keyboard navigation and console-error-free loads.
  - Add an axe-core accessibility check if time allows.
  - pytest covers pipeline invariants: LP feasibility, duals' signs, route length monotonicity under restrictions, schema validation of every exported JSON (jsonschema).
- **CI/CD:** a GitHub Actions workflow that runs `uv sync --frozen` and the fast pytest suite, then Playwright against `python -m http.server`, then `actions/upload-pages-artifact` and `actions/deploy-pages`. Data refresh stays manual and offline. Do **not** fetch live data in CI unless the source licence allows it, and keep each deploy under the 10-minute timeout.

**Effort estimate (high uncertainty)**

| Work | Hours |
|---|---|
| Data sourcing and licence checks | 15–30 |
| Ingest/clean/DuckDB SQL | 10–20 |
| Routing and network | 10–20 |
| LP/MIP and scenarios | 12–25 |
| Change points | 5–10 |
| LLM brief generation and evaluation harness | 15–30 |
| Frontend (map plus 4–6 views) | 25–45 |
| Tests/CI | 8–15 |
| Docs/deck | 8–15 |
| **Total** | **about 110–210 h** |

- An MVP that cuts the LLM evaluation to a small N and uses 3 views is about 60–110 h.
- The largest risk is public-data availability and licensing (port-call or transit data), not code.

### Gaps
- No verified bundle size for DuckDB-WASM or MapLibre GL JS, and no verified size for a regional PMTiles extract. Measure locally.
- Licence text for Barlow Condensed and DM Sans was not rendered in-session. Confirm OFL from the upstream repos (googlefonts/barlow could not be fetched).
- MapLibre demo-tiles terms of use were not verified.
- uv, Playwright, OR-Tools and PuLP documentation were not fetched this session; recommendations draw on general knowledge.
- Thermal behaviour of the M4 Air under sustained load was not measured.

---

## Part 3: AI and decision intelligence: who does what, how to evaluate it, and how to secure it

### Takeaway
In maritime and supply-chain planning, deterministic tools should own the numbers: rules, statistics and optimisation. ML is for prediction where labelled history exists. GenAI is best used narrowly, to **explain** solver outputs and **draft** briefs from structured evidence, not to make decisions. Research supports this split:
- OptiGuide keeps the solver as the source of truth and uses the LLM to translate what-if questions.
- Benchmarks show LLMs still formulate industrial optimisation models poorly: 25–38 % accuracy on IndustryOR, against 76 % for experts.

For a static site, the safest and most reproducible design is to **precompute LLM outputs offline, validate them against a schema and evidence, and ship them as static JSON**, compared head-to-head with a deterministic template baseline that has the same information.

### Cited Findings

**OptiGuide (Microsoft Research)**
- *Large Language Models for Supply Chain Optimization* (Li, Mellou, Zhang, Pathuri, Menache). It takes plain-text queries and returns insights about optimisation outcomes, and it **keeps the combinatorial optimisation solver** to quantify answers to what-if questions.
- Its design "does not require sending proprietary data to LLMs".
- The authors built a general benchmark for LLM output accuracy, and the system was demonstrated on server placement in Microsoft's cloud supply chain.
- Source: [arXiv:2307.03875](https://arxiv.org/abs/2307.03875v2). Accuracy figures are in the full PDF, not the abstract, and were not extracted.
- Microsoft Research says OptiGuide "has been used in production to answer 'what if' questions from cloud supply chain planners", aiming to "democratize decision making by bringing together optimization and generative AI tools" ([MSR blog](https://www.microsoft.com/en-us/research/blog/optiguide-genai-for-supply-chain-optimization/)).

**Simchi-Levi et al.**
- *Large Language Models for Supply Chain Decisions* (Simchi-Levi, Mellou, Menache, Pathuri, 2025). Planners spend much of their time understanding and explaining tool recommendations, running what-ifs and updating models. The paper proposes LLMs to explain outputs and let users interact with tools.
- It claims decision time falls from "days and weeks" to "minutes and hours".
- The abstract gives **no quantitative evaluation and no limitations discussion** ([arXiv:2507.21502](https://arxiv.org/abs/2507.21502v1)). Treat it as a vendor/academic position, not evidence.

**LLMs formulating optimisation models (ORLM)**
- Zero-shot accuracy:

| Model | NL4Opt | MAMO ComplexLP | IndustryOR |
|---|---|---|---|
| GPT-4 | 47.3 % | 14.6 % | 28.0 % |
| ORLM fine-tuned 7–8B models | 84–87 % | 32–44 % | 25–38 % |

- The paper notes ORLMs "still underperform relative to the average student" on complex problems (student 44.0 %, expert 76.0 % on IndustryOR) ([ORLM, arXiv:2405.17743](https://arxiv.org/html/2405.17743v5)).
- Related work: [LM4OPT, arXiv:2403.01342](https://arxiv.org/pdf/2403.01342) (not fetched).

**Hallucination**
- Taxonomy reference: Huang et al., *A Survey on Hallucination in Large Language Models: Principles, Taxonomy, Challenges, and Open Questions* ([arXiv:2311.05232](https://arxiv.org/abs/2311.05232v2); only the title and listing were retrieved, not the content).
- A later broad survey: [arXiv:2507.02870](https://arxiv.org/html/2507.02870v1) (not fetched).

**Existing portfolio**
- The repos show no LLM usage (Part 1 grep). grounded-no-more already holds the "models run offline; site loads exported results" pattern ([live site](https://akashgajjar07-hue.github.io/grounded-no-more/)), which extends naturally to "LLM briefs generated offline".

### Inferences

**1. Who does what in maritime disruption to inventory exposure planning** (design judgement, informed by the sources above)

| Layer | Best tool | Example in "Against the Current" |
|---|---|---|
| Hard constraints and policy | **Rules** | Chokepoint closed, so remove edges; port capacity caps; customs dwell minimums; "flag if cover < lead-time delta" |
| Signal detection | **Statistics** | ruptures change points on transit counts or freight index; robust z-scores; seasonal baselines |
| Prediction with history | **ML** (only if labelled history exists) | Port dwell-time or ETA-delay regression. Optional, since LightGBM was already shown, so do not headline it |
| Allocation and diversion | **Optimisation** (LP/MIP, HiGHS) | Reroute volume across Jebel Ali / Khalifa / Fujairah / Sohar-to-road under capacity and cost; duals = value of one extra unit of port capacity |
| Network what-if | **Graph algorithms** | searoute/NetworkX shortest paths under restrictions; extra days and nautical miles |
| Explanation and drafting | **GenAI (constrained)** | Turn the evidence JSON plus solver output into a 150-word brief for a planner or executive |
| Agents | **Mostly out of scope** | Multi-step tool use (fetch, solve, explain) adds failure modes. Use at most an *offline* scripted pipeline, not an autonomous agent. OptiGuide's production use was with a solver underneath |
| Accountability | **Humans** | Accept/override the recommendation, set risk appetite and service targets, handle supplier and customer calls, sign off any claim that leaves the building |

**2. Evaluation design: LLM vs template with equal information**

- **Tasks** (each item is one scenario JSON with evidence fields, solver output and constraints):
  - T1, disruption brief: what happened, the exposure, the recommended action, confidence.
  - T2, explaining the optimisation output: why volume moved to port X, and what binds.
  - T3, exception triage: rank about 20 SKU/lane exceptions and justify the top 5.
- **Arms:**
  - A, a deterministic Jinja-style template filled from the same JSON (the baseline);
  - B, an LLM grounded on the JSON only;
  - C (optional), the LLM plus a deterministic post-check that repairs or rejects outputs.
  - All arms get identical fields. No web access.
- **Items:** about 40–80 scenarios: baseline, Red Sea closure, Hormuz closure, port-capacity shock, a **missing-data** variant, and a **contradictory-data** variant. Include about 15–20 % items that should trigger abstention.
- **Runs:** 5 samples per item for B and C at the production temperature, to measure consistency. A is deterministic, so 1 run.

| Metric | How measured |
|---|---|
| Decision quality | Does the recommended action match the solver-optimal / rule-correct action? Accuracy, and cost regret = cost(recommended) − cost(optimal) re-evaluated by the solver |
| Feasibility / constraint violations | Re-run any numeric suggestion through the LP feasibility check; count capacity, cover or lead-time violations |
| Unsupported claims rate | Split the output into atomic claims. Each must cite a `field_path` whose value matches (automatic string/number check, plus a human spot-check of about 20 %). Rate = uncited or mismatched claims ÷ all claims |
| Numeric fidelity | Share of numbers in the text that equal source values within the rounding rule |
| Appropriate abstention | On missing or contradictory items: precision and recall of `"status":"insufficient_evidence"`. On complete items: false-abstention rate |
| Consistency | Across 5 runs: agreement of the recommended action (mode share), variance of the ranked top-5 (Kendall τ), semantic drift |
| Explanation quality | Blind human rubric (1–4 each): correctness, completeness of the binding constraints, actionability, clarity for a non-technical reader, calibrated uncertainty language. At least 2 raters, report inter-rater agreement. An LLM judge is acceptable only as a secondary signal and must be validated against the humans |
| Cost | Tokens × price per item (offline). Template ≈ 0 |
| Latency | Wall-clock per item. Template is milliseconds |
| Schema validity | Share passing the JSON Schema on the first try |

- **Decision rule, stated in advance:** the LLM arm "earns its place" only if it beats the template on the explanation rubric **and** is non-inferior on decision quality, unsupported claims (for example at most 2 %), constraint violations (0 tolerated after the post-check) and abstention recall.
- Otherwise the honest finding is "templates suffice; the LLM adds prose only". That is a valid and portfolio-worthy result, consistent with the existing repos' "findings that do not flatter the method" style.

**3. Grounding pattern**
- The LLM receives only `evidence.json`: scenario facts with `source`, `as_of` and a provenance tag (REAL, DERIVED, ASSUMED or SIMULATED, reusing the grounded-no-more convention), solver results (objective, flows, binding constraints, duals) and rules fired.
- The system prompt forbids outside knowledge. Every sentence must carry `cites: ["evidence.flows[2].teu", ...]`.
- Output JSON Schema: `{status: ok|insufficient_evidence, headline, claims:[{text, cites[]}], recommended_action:{id from allowed enum}, confidence: low|med|high, caveats[]}`. The action **must come from an enum produced by the solver or rules**, so the LLM cannot invent actions.
- Validator: schema check, then every cite resolves, then every number in the text matches a cited value, then the action is in the enum, then reject or regenerate (at most 2 tries), then fall back to the template. Log every rejection; the rejection rate is itself a metric.
- Refuse when required fields are null or flagged stale (`as_of` older than N days).

**4. Secure architecture for a static site**
- **Recommended: precompute offline.**
  - Briefs are generated on the Mac with the API key in a local `.env` (gitignored), validated, and written to `docs/data/briefs/*.json` together with model ID, prompt hash, evidence hash, temperature and timestamp.
  - The site shows the brief next to the template version, with an "AI-generated, validated against evidence; see cites" label.
  - Benefits: zero key exposure, zero runtime cost, reproducible and auditable, and fits GitHub Pages with no backend.
  - Trade-off: it cannot answer arbitrary new questions, which is acceptable for a portfolio.
- **Optional: a serverless proxy.**
  - A Cloudflare Worker (or similar) holds the key as a secret, accepts only `{scenario_id, question_id}` from an allow-list (not free text), returns cached responses, applies per-IP rate limits, a daily spend cap, CORS limited to the Pages origin, and a request-size cap.
  - It adds operational and abuse risk plus ongoing cost, and the cached-only mode is effectively the precompute option. Not recommended for v1. Worker features and limits were not verified this session.
- **Never put keys in frontend JS, even "restricted" ones.** Run a secret scan in CI; grounded-no-more already has a `test_public_scan.py` pattern to reuse.

**5. Findings that feed the cross-industry capstone "The Decision Gap"**
- The gap is in the *last mile*: from correct analysis to an action someone will take and defend. The literature's own framing is that planners lose time explaining and adjusting tools ([Simchi-Levi et al.](https://arxiv.org/abs/2507.21502v1)), not computing.
- The pattern carries across retail, FMCG, aviation and maritime: the solver or statistics own the numbers, rules own the constraints, the LLM owns wording within evidence, and the human owns accountability. Each portfolio project can be re-scored on "time to defensible decision", "unsupported-claim rate" and "override rate".
- Measured evidence from this project's A/B (template vs LLM) is the transferable asset: evidence of *when* GenAI adds value beyond templates, including honest null results.
- Reusable artefacts for the capstone: the evidence-JSON schema, the claim-citation validator, the evaluation rubric, the abstention test set design, and the "precompute and ship" security pattern.

### Gaps
- OptiGuide's benchmark accuracy numbers and safeguard-agent architecture were not extracted (abstract and blog only). Read the [full PDF](https://arxiv.org/pdf/2307.03875) before quoting figures.
- No peer-reviewed study was found, in this session, that specifically measures LLM hallucination rates in *supply-chain or maritime* decision briefs. The evaluation design above is original and should be presented as such.
- The Huang et al. hallucination survey's content was not read; cite it as a taxonomy reference only.
- Cloudflare Worker rate-limiting and secrets features, and current LLM API pricing, were not verified.
