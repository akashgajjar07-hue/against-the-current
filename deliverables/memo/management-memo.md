# Management memo: responding when the route becomes unreliable

**To:** Head of Supply Chain, Meridian Gulf Trading LLC (fictional) · **Re:** Container response to the Strait of Hormuz disruption · **Status:** draft for review · **Source of every number:** `engine/RESULTS.md` (Protocol v2)

> **Provenance.** Meridian Gulf Trading LLC (KEZAD, Abu Dhabi) is a FICTIONAL importer. All its inputs (containers, stock, costs, capacities, probabilities) are ASSUMED; every result below is SIMULATED. Differences between policies are simulated cost differences on an invented case, **not savings**.

## 1. Bottom line

- **With every change-of-destination (COD) request accepted**, the stochastic optimiser (P5) had a mean simulated cost of AED 79,656 against AED 91,017 for the better planner rule (P2+), a gap of 12.48% (AED 11,362 +/- 139). Case A, base set.
- **Once carriers may refuse COD requests, the answer depends on how they refuse.** Independent refusals: no material difference at q = 0.2-0.4 (q* = 0.2 on the grid, 0.188 interpolated). Vessel-level (correlated) refusals: the optimiser stays materially better at every q (about 6-12% in Case A, 7.5-9.2% in Case B).
- **No optimiser passed its own test.** All 16 primary cells of the acceptance test registered before any result FAIL (16 of 16). We report that as the main result, not a footnote.

## 2. What we found, including what did not work

- **The model reproduces the original case exactly** (fixed routing P0 plan total 202,220; deterministic MIP P4 plan total 50,644). The planning workbook rebuilds both totals with live formulas.
- **A plan that looks best on planning dates is not best in simulation.** P4 has the lowest plan-date total (50,644) but a simulated mean of 82,102, above P5 at 79,656. Plans should be compared across simulated delays, not on one set of dates.
- **Closest to passing:** Case B P5r(0.3) under v2 passed (i) advantage 6.32%, (ii) CVaR ratio 0.821 and (iii) fill, but failed (iv) robustness: it holds in S1 and S4, not in S2 or S3.
- **Case B, 30% independent refusal:** the refusal-aware plan (diverts K2,K5, flies 307 drill kits) is cheaper than P2 by AED 2,809 +/- 416 (3.2% of P2's 88,310; cheaper in 77.3% of scenarios). Small, and not robust.
- **Where the optimiser's edge comes from at high refusal:** buying more drill air freight, up to the whole 1,200 kg allotment. The fixed rules do not know the refusal rate, so the right-hand side of the frontier overstates the gap against a planner who does. A refusal-aware rule was not tested.
- **Air freight depends on an accounting question.** If air-freighted units are charged at purchase value, optimiser air freight drops to zero or near zero; only when air units fully replace a future purchase order does the plan come back.
- **Stability.** Case A diversion (K1,K3,K4) is stable across penalties and seeds. Case B flips between K1,K4 and K3,K5 (out-of-sample 71,524-72,278, a near-tie). Air freight is a range, not a point: Case A drill 0-254 and LED 0-219 across penalty scales.

## 3. Decision rules under uncertainty (proposed for discussion)

1. **Ask the carrier first.** Before optimising anything, find out whether a COD request for this vessel will be accepted and whether refusals are decided per vessel. That one fact decides whether the optimiser is worth running.
2. **If refusals are per vessel, spread the requests.** Do not put every diversion on one vessel call; in Case B the planner rule's two diversions share one vessel, so one refusal stops both.
3. **Fly only what replaces a future order.** Treat air freight as the hedge against refusal, but only for units that substitute a purchase order; otherwise the model does not support flying.
4. **Never decide on plan dates alone.** Compare plans across simulated delays and refusals; use the workbook to explain a plan, not to choose it.
5. **Call near-ties near-ties.** Where the model cannot separate plans (Case B), decide on what it leaves out (customer priority, carrier relationship) and write down why.
6. **Re-decide weekly** as the PortWatch signal and carrier answers update. The model is one decision over a fixed horizon.

## 4. Limitations

- The importer and all its numbers are invented. Shortage penalties are proxies for lost margin and goodwill, not cash.
- The refusal probability, the parameter that matters most, has no data behind it. Its structure (independent or per vessel) is assumed.
- One decision point, no rolling re-planning; unshipped purchase orders (mode change, split, defer) are not modelled.
- PortWatch disruption detection is retrospective: historical publication dates of observations are unknown.
- The critical reviews in `research/` are AI-generated, not professional validation.

## 5. Case A policies at a glance (SIMULATED, base set)

| Policy | Type | Diverted | Air | Mean | CVaR95 | Fill |
|---|---|---|---|---|---|---|
| P0 | reference | none | none | 232,144 | 544,151 | 50.2% |
| P2 | rule | K1,K4,K5 | drill 200, LED 300 | 95,055 | 153,922 | 66.7% |
| P2+ | rule | K1,K2,K5 | drill 100, LED 450 | 91,017 | 167,653 | 75.0% |
| P4 | optimiser | K1,K3,K4 | drill 100 | 82,102 | 177,499 | 72.3% |
| P5 | optimiser | K1,K3,K4 | drill 203, LED 63 | 79,656 | 157,196 | 74.1% |
| P6 | optimiser | K1,K3,K4 | drill 280, LED 180 | 81,189 | 145,315 | 75.9% |
| P5r(0.3,independent) | optimiser | K1,K4,K5 | drill 269, LED 95 | 93,655 | 151,723 | 65.1% |

Base set: correlated delays, every COD accepted. Mean and CVaR95 (average of the worst 5%) over 10,000 simulated scenarios, in AED. The workbook shows the plan-date (deterministic) totals. Lower is better; none of these is a saving. P5r(0.3) was decided assuming 30% refusal, so it looks worse here, where nothing is refused.

## 6. Proposed next steps (for the author to decide)

- Interview practitioners, carrier refusal of COD requests first (`deliverables/docs/interview-guide.md`).
- If a further experiment is run, register a refusal-aware planner rule as a comparator before seeing results.
- Replace the most influential assumptions (refusal structure, truck slots, whether air units replace orders) with sourced values, and label them.

<p class="foot">Protocol v2 SHA256 83adac84678b49ce... (frozen before results; deviations in protocol/DEVIATIONS.md). Maritime context: Source: International Monetary Fund, PortWatch, https://portwatch.imf.org (AIS data via the UN Global Platform); computed indicators DERIVED. Importer FICTIONAL; inputs ASSUMED; outputs SIMULATED.</p>
