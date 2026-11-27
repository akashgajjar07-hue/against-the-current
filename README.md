# AGAINST THE CURRENT
**When trade routes break, supply chains must adapt.** · Project 04 of *The Intelligent Chain* by Akash Gajjar

An interactive research publication on how a UAE importer should respond when its maritime route becomes unreliable, built around the 2026 Strait of Hormuz disruption.

> **Provenance.** Maritime observations (International Monetary Fund, PortWatch), events and geography are **REAL**. Indicators computed from them are **DERIVED**. The importer, *Meridian Gulf Trading LLC* (KEZAD), is **fictional**: its containers, stock, costs and capacities are **ASSUMED**, and every outcome is **SIMULATED**. Nothing here is a measure of commercial savings.

## The finding, in one paragraph
Measured against its own tests, registered before any result was seen, **no optimiser passed**. Its advantage over a planner's rule of thumb depended on *how* carriers refuse diversion requests. With vessel-level (correlated) refusals it stayed about 6–12% cheaper than the best rule in simulated cost. With independent refusals at roughly 20–40% it was no longer materially better. The claim narrowed in steps: a first comparison against the days-of-cover rule (16.2%, superseded), then 12.5% against a stronger rule, then refusal-dependent. Every number is in `engine/RESULTS.md`. The protocol was committed before the results (`protocol/`).

## Repository map
| Path | What |
|---|---|
| `site/` | The website: five chapters, static, deployed to GitHub Pages |
| `engine/atc/` | Decision model: eligibility gate, refusal models, MIP/SAA/CVaR, policies, metrics, exporters |
| `pipeline/` | PortWatch fetch → validate (golden checks) → detection → geography → evidence |
| `protocol/` | Experiment protocol v2 (frozen before results) and declared deviations |
| `deliverables/` | Excel planning workbook, DuckDB SQL, Power BI guide, management memo, interview guide |
| `research/` | Original research report, reviews, response, notes, original scripts |
| `docs/` | Contracts, design system, specs |

## Run it
```bash
make setup        # uv environment + Playwright browser
make test         # unit tests
make data         # fetch + validate real PortWatch data (manual, infrequent; needs internet)
make experiments  # full Protocol v2 run (~20 min on an M-series Mac)
make deliverables
make serve        # http://localhost:8000
```

## Data and licences
**PortWatch** (Daily_Chokepoints_Data and Daily_Ports_Data). Source: International Monetary Fund, PortWatch, https://portwatch.imf.org (AIS data via the UN Global Platform).
- **Terms:** [IMF Copyright and Usage, Special Terms for Statistical Data](https://www.imf.org/en/about/copyright-and-terms), reviewed 27 Nov 2026. Reuse is permitted with attribution. This is non-commercial portfolio use; commercial reuse would require permission from copyright@imf.org. Recorded in `data/snapshots/<snapshot>/manifest.json`.
- **Material transformation:** 7-day trailing means, robust z-scores against a fixed 2019–2022 baseline, and change-point detection computed by the author; raw daily values are unaltered. The raw snapshot CSVs in `data/snapshots/` are redistributed as fetched, and every computed indicator is labelled DERIVED.
- **Refreshes are manual and infrequent.** The IMF prohibits bulk download by automated technology without explicit permission, so there is no scheduled fetch. A human starts each refresh (`make data` locally, or the "Manual PortWatch refresh" workflow), and the result goes through review before it is deployed.

**Other sources.** Natural Earth (public domain). `searoute` (Apache-2.0) gives schematic geometry, not navigation. Fonts: Barlow Condensed, DM Sans and DM Mono (SIL OFL 1.1, licences in `site/assets/fonts/licenses/`). Code: MIT.

## Built with AI assistance
The code was drafted with AI assistance. Problem framing, assumptions, decisions and interpretation are the author's; see `deliverables/docs/contributions.md`. The critical reviews in `research/` are AI-generated, not professional validation.

The two protocol commits carry a placeholder build identity from the research phase; their hashes are kept unchanged as pre-registration evidence.
