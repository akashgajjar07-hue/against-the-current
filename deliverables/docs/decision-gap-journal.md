# Decision-gap journal

> **Provenance.** Meridian Gulf Trading LLC (KEZAD) is a FICTIONAL importer. Its inputs are ASSUMED and every
> model result is SIMULATED. Nothing here is a measure of savings.

A running log of gaps between what the model can decide and what a real decision needs. Each entry: the gap, the
evidence in this repo, what would close it, and status. The entries below were seeded by the Deliverables agent from
`engine/RESULTS.md` and `protocol/DEVIATIONS.md`; the "Author's note" fields are for Akash Gajjar
(`TODO(Akash)`) and must not be filled by an AI agent. Add practitioner answers (anonymised) as new entries.

| # | Gap | Evidence | What would close it | Status |
|---|---|---|---|---|
| G1 | **Refusal of change-of-destination (COD) requests is unmeasured.** The optimiser's value depends on whether refusals are independent or per vessel. | RESULTS.md s.4 (refusal frontier): independent refusal makes the gap non-material over part of the q range; correlated refusal does not. | Practitioner answers on frequency and per-vessel vs per-box decisions (interview guide s.1). | Open |
| G2 | **The rules compared against do not know the refusal rate.** At high q the optimiser's edge is mostly extra drill air freight. | RESULTS.md summary point 2 (caveat). | Pre-register a refusal-aware planner rule as a comparator in any future protocol. | Open (not in protocol v2) |
| G3 | **Whether air-freighted units replace a future order** changes the air-freight answer completely. | RESULTS.md s.5 (economics E-A to E-E). | Ask how importers account for flown stock (interview guide s.4). | Open |
| G4 | **Case B diversion choice is a near-tie** and flips with penalty scale and SAA seed. | RESULTS.md s.7 and s.8. | Decide on unmodelled factors and record why; better penalty evidence. | Open |
| G5 | **The pre-registered v2 (iii) 0.70 adhesive floor was missed by every primary Case A optimiser variant.** It is reachable in principle: the service-first plan P3 reaches 77.9% adhesive (not one of the 16 primary evaluations, never run through the full acceptance test). Earlier wording that called it "unreachable" was corrected on 2026-12-10. | DEVIATIONS.md s.F and s.G. | Nothing after the fact: recorded, not changed. A future protocol should set the floor knowing its cost trade-off, before results. | Recorded (corrected) |
| G6 | **Detection is retrospective.** Historical publication dates of PortWatch observations are unknown. | site/data/signal/detection.json notes. | Record fetch dates going forward (weekly snapshots) to measure real availability lag. | Open |
| G7 | **One decision point.** The model decides once over a fixed horizon; real teams re-decide weekly. | engine/atc (single-stage SAA). | Rolling-horizon evaluation (not implemented). | Open |
| G8 | **Unshipped purchase orders (E0) are not modelled:** mode change, split, defer. | engine/atc/config.py ELIGIBILITY_STATES. | Add PO-level options to a future case. | Open |
| G9 | **Plan-date optimum misleads.** The deterministic MIP has the lowest plan-date total but not the lowest simulated mean. | RESULTS.md s.1 and s.2A; workbook Checks. | Always compare plans across simulated scenarios. | Documented |

## Author's notes
- Which of these gaps matter most to Akash, and why: TODO(Akash)
- Gaps Akash would add: TODO(Akash)

## Practitioner entries (anonymised)
_None yet._ Template:

```
Date:            YYYY-MM-DD
Role (anon):     e.g. forwarder, KEZAD
Question:        e.g. interview guide 1.2 (per-box vs per-vessel refusal)
Answer summary:  own words, no confidential detail
Affects gap:     G1
Assumption change proposed (not applied until the author decides): ...
```
