# Power BI guide: Against the Current

> **Provenance.** Maritime counts are REAL (Source: International Monetary Fund, PortWatch, https://portwatch.imf.org (AIS data via the UN Global Platform)); indicators computed from
> them are DERIVED. Material transformation: weekly means and 2019–2022 same-ISO-week baselines computed by the author; raw daily values are unaltered. Used non-commercially under the IMF Special Terms for Statistical Data
> (https://www.imf.org/en/about/copyright-and-terms); commercial reuse would require permission from copyright@imf.org. The importer, Meridian Gulf Trading LLC (KEZAD), is **FICTIONAL**: its inputs are ASSUMED and
> every model result is SIMULATED. No page may present a simulated difference as a saving. Every visual title carries
> its provenance label.

No `.pbix` file is shipped: the repository is built on macOS, and Power BI Desktop cannot run there. This guide plus
the CSVs in `data/` are enough to build the report in about an hour.

## 1. Where to run Power BI Desktop
- **Power BI Desktop is Windows-only.** There is no macOS version.
- **On an Apple silicon Mac:** run Windows 11 on ARM in a VM (e.g. Parallels Desktop) and install Power BI Desktop
  there. The project spec notes that a Windows 11 ARM cumulative update from September 2025 or later is needed; check
  Microsoft's current Power BI Desktop system requirements before installing. Keep the VM at 4 virtual CPUs or fewer
  on a fanless MacBook Air.
- **Or** use any Windows 10/11 PC.
- The Power BI web service can view and lightly edit a published report, but building the model below needs Desktop.

## 2. Refresh the CSVs (on the Mac, before copying them to Windows)
```bash
make deliverables     # or the three commands below
uv run python deliverables/excel/build_workbook.py
uv run python deliverables/sql/export_model_tables.py   # model tables -> deliverables/powerbi/data/
uv run python deliverables/sql/run_queries.py           # PortWatch weekly tables -> deliverables/powerbi/data/
```
If no validated PortWatch snapshot exists, the three `pw_*` files are not written and the Port Signal page must
show a "NO DATA" card, never placeholder numbers.

## 3. Files in `data/`
| File | Grain | Provenance |
|---|---|---|
| `dim_case.csv` | case (A, B) | ASSUMED |
| `dim_policy.csv` | case x policy | ASSUMED (rules) / SIMULATED (optimiser decisions) |
| `dim_sku.csv` | case x SKU | ASSUMED |
| `dim_container.csv` | case x container | ASSUMED (carriers and vessels fictional) |
| `bridge_container_sku.csv` | case x container x SKU (units) | ASSUMED |
| `fact_policy_route.csv` | case x policy x container (WAIT/KF) | ASSUMED / SIMULATED |
| `fact_results.csv` | case x policy (mean, CVaR95, fill, deterministic total...) | SIMULATED |
| `fact_fill_by_sku.csv` | case x policy x SKU | SIMULATED |
| `fact_paired.csv` | case x policy x comparator (P2, P2+) | SIMULATED |
| `fact_trajectory.csv` | case x policy x SKU x week (net inventory) | SIMULATED |
| `fact_frontier_eval.csv` | case x refusal model x q x policy role | SIMULATED |
| `fact_frontier_point.csv` | case x refusal model x q (label, CI, q*) | SIMULATED |
| `fact_stress.csv` | case x stress x policy | SIMULATED |
| `pw_01_weekly_transits_yoy.csv` | chokepoint x ISO week | DERIVED from REAL |
| `pw_02_disruption_episodes.csv` | chokepoint x episode | DERIVED from REAL |
| `pw_03_uae_coast_share.csv` | ISO week (Fujairah vs Gulf-coast calls; Khor Fakkan excluded, low AIS coverage) | DERIVED from REAL |

Import: *Get data > Text/CSV*, one file at a time (or *Folder* and filter). In Power Query set `q`, `fill`,
`rel_advantage`, ratios and shares to Decimal; AED columns to Whole number; `week_start` to Date. Keep `provenance`
columns: visuals use them in tooltips.

## 4. Star schema
Power BI relationships need single-column keys. Add these custom columns in Power Query:
- `PolicyKey = [case_id] & "|" & [policy_id]` on `dim_policy`, `fact_results`, `fact_fill_by_sku`, `fact_paired`,
  `fact_trajectory`, `fact_policy_route`, `fact_stress`.
- `SkuKey = [case_id] & "|" & [sku_id]` on `dim_sku`, `fact_fill_by_sku`, `fact_trajectory`, `bridge_container_sku`.
- `ContainerKey = [case_id] & "|" & [container_id]` on `dim_container`, `fact_policy_route`, `bridge_container_sku`.
- `FrontierKey = [case_id] & "|" & [refusal_model] & "|" & Text.From([q])` on both frontier tables.

```
                 dim_case (case_id)
                      | 1:*
        +-------------+--------------+-------------------+
        |                            |                   |
   dim_policy (PolicyKey)       dim_sku (SkuKey)    dim_container (ContainerKey)
     | 1:*  fact_results           | 1:* fact_fill_by_sku   | 1:* fact_policy_route
     | 1:*  fact_fill_by_sku       | 1:* fact_trajectory    | 1:* bridge_container_sku
     | 1:*  fact_paired
     | 1:*  fact_trajectory
     | 1:*  fact_stress
     | 1:*  fact_policy_route

   fact_frontier_point (FrontierKey) 1:* fact_frontier_eval      dim_case 1:* fact_frontier_point

   dim_date (Date)  1:* pw_01_weekly_transits_yoy[week_start], pw_03_uae_coast_share[week_start]
   dim_chokepoint (portid) 1:* pw_01_weekly_transits_yoy, pw_02_disruption_episodes
```
- `dim_date`: `CALENDAR(DATE(2019,1,1), MAX(pw_01_weekly_transits_yoy[week_start]))` with ISO year/week columns.
- `dim_chokepoint`: `DISTINCT(SELECTCOLUMNS(pw_01_weekly_transits_yoy, "portid", [portid], "name", [portname]))`.
- Single-direction filters from dimensions to facts. `dim_case` filters `dim_policy`, `dim_sku`, `dim_container`.

## 5. DAX measures
```DAX
-- SIMULATED (model)
Mean cost (AED)       = SUM ( fact_results[mean_aed] )                       -- use with one policy in context
CVaR95 (AED)          = SUM ( fact_results[cvar95_aed] )
Fill rate             = AVERAGE ( fact_results[fill] )
Plan-date total (AED) = SUM ( fact_results[det_total_aed] )

Diff vs P2 (AED) =
    CALCULATE ( SUM ( fact_paired[diff_mean] ), fact_paired[comparator] = "P2" )
Diff vs P2 CI95 +/- =
    CALCULATE ( SUM ( fact_paired[ci95_half] ), fact_paired[comparator] = "P2" )
Diff vs P2 label =
    VAR d = [Diff vs P2 (AED)]  VAR h = [Diff vs P2 CI95 +/-]
    RETURN IF ( ISBLANK ( d ), BLANK (),
        FORMAT ( d, "#,##0" ) & " +/- " & FORMAT ( h, "#,##0" ) & " AED (SIMULATED cost difference, not savings)" )

Frontier mean (AED)   = SUM ( fact_frontier_eval[mean_aed] )                 -- legend: policy_role
P5r advantage         = AVERAGE ( fact_frontier_point[rel_advantage] )
Material?             = SELECTEDVALUE ( fact_frontier_point[label] )
q* (grid)             = MAX ( fact_frontier_point[q_star_grid] )

Units short (week)    = SUMX ( fact_trajectory, MAX ( 0, - fact_trajectory[net_inventory] ) )

-- DERIVED (PortWatch)
Weekly transits       = SUM ( pw_01_weekly_transits_yoy[transits] )
Prior-year transits   = SUM ( pw_01_weekly_transits_yoy[transits_prior_year] )
YoY change            = DIVIDE ( [Weekly transits] - [Prior-year transits], [Prior-year transits] )
Baseline 2019-2022    = SUM ( pw_01_weekly_transits_yoy[baseline_2019_2022] )
Ratio to baseline     = DIVIDE ( [Weekly transits], [Baseline 2019-2022] )
// East coast = Fujairah only. Khor Fakkan (port561) is excluded: low AIS coverage, not a measure of terminal throughput.
East-coast call share = DIVIDE ( SUM ( pw_03_uae_coast_share[east_calls] ), SUM ( pw_03_uae_coast_share[all_calls] ) )
East-coast container share =
    DIVIDE ( SUM ( pw_03_uae_coast_share[east_container_calls] ), SUM ( pw_03_uae_coast_share[all_container_calls] ) )
Latest complete week  = MAX ( pw_01_weekly_transits_yoy[week_start] )
Data status           = IF ( ISBLANK ( [Latest complete week] ), "NO DATA", "IMF PortWatch, week of " & FORMAT ( [Latest complete week], "yyyy-mm-dd" ) )
```

## 6. Page designs
Theme (Port Signal identity, light only, no dark dashboard, no gradients, square corners): background `#F4F2EC`
(concrete), text `#181C20` (graphite), accent text `#A8320B` (burnt), data accent `#FF5A1F` (orange, never for text on
concrete), neutral `#A7B8C2` (steel). Status colours, never orange: normal `#5E7686`, watch `#E8B931`, disrupted
`#7A1F5C`, recovered `#1F6FB2`. Fonts: DM Sans (body), Barlow Condensed (titles ≥ 28 px), DM Mono (numbers) if
installed; otherwise Segoe UI. Visual borders off, corner radius 0.

**Page 1 - Port Signal (REAL / DERIVED).** Title: "Strait of Hormuz transits vs 2019-2022 baseline (DERIVED from IMF
PortWatch)". Line chart: `week_start` x `Weekly transits` and `Baseline 2019-2022`, slicer on chokepoint. Card:
`Ratio to baseline` for the latest week; card: `Data status`. Table: `pw_02_disruption_episodes` (episodes = ≥ 2
consecutive weeks below 50% of baseline; descriptive, not the site's pre-registered detection). Second chart: east-coast
container share vs baseline share (Fujairah only: Khor Fakkan is excluded because PortWatch's counts there reflect low AIS coverage, not terminal throughput). Footer text box: "Source: International Monetary Fund, PortWatch, https://portwatch.imf.org (AIS data via the UN Global Platform).
Material transformation: weekly means and 2019–2022 same-ISO-week baselines computed by the author; raw daily values are unaltered."

**Page 2 - Policy comparison (SIMULATED).** Banner text box: "Fictional importer. Inputs ASSUMED. Results SIMULATED.
Not savings." Slicer: case. Clustered bar: `Mean cost (AED)` and `CVaR95 (AED)` by policy (sorted by
`dim_policy[policy_order]`). Table: policy, diverted, air units, mean, CVaR95, fill, `Diff vs P2 label`. Matrix: fill by
SKU (rows policy, columns SKU). Callout: "No optimiser passed the pre-registered acceptance test (engine/RESULTS.md s.3)."

**Page 3 - Refusal frontier (SIMULATED).** Slicers: case, refusal model. Line chart: x = `q`, y = `Frontier mean (AED)`,
legend = `policy_role` (P2, P2+, P5, P5r, P6r). Column chart under it: `P5r advantage` by q, conditional colour by
`Material?`. Card: `q* (grid)`. Caption: "P2/P2+ are fixed rules that do not know q; the gap at high q is partly extra
air freight."

**Page 4 - Inventory on plan dates (SIMULATED).** Slicers: case, policy. Line chart: week x `net_inventory` by SKU, with
a zero reference line (below zero = backlog). Table: `fact_policy_route` routing per container. Note: "Planning dates,
average demand; same numbers as the Excel workbook's Inventory sheet."

**Page 5 - Provenance and sources.** Text: the provenance legend (REAL / DERIVED / ASSUMED / SIMULATED), protocol
SHA256 (from `site/data/model/*.json` meta), link to `engine/RESULTS.md`, IMF PortWatch attribution and terms
(non-commercial; derived data labelled).

## 7. Checks before sharing
- Card values match `engine/RESULTS.md` (e.g. Case A P5 mean and P2 mean on page 2).
- Every visual title or subtitle contains REAL, DERIVED or SIMULATED.
- No visual, title or tooltip uses the word "savings".
- The PortWatch pages show NO DATA when the `pw_*` files are absent.
