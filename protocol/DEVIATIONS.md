# Deviations and clarifications: Experiment Protocol v2

Protocol: `experiment_protocol_v2.yaml`, SHA256 `83adac84678b49cea1430c476235da21f4d99682398510637f318fe433bc504d`,
committed in `1480b1a` ("Freeze experiment protocol v2 (before results)") before any v2 result was computed.
This file was written **after** the results. Nothing in the YAML, and no criterion, was changed after results.

## A. Runtime fallbacks: none used
- All frontier solves used S=300 (seed 7). P6r was re-optimised on the **full** q grid (0.0 to 1.0 in steps of 0.1) for both refusal models and both cases. The coarse-grid and S=200 fallbacks allowed by the protocol were not needed.
- Every solve returned HiGHS status `Optimal` (asserted). Full run: 1,171.5 s wall-clock on one Linux container, with up to 4 threads.
- Closest call to the 120 s limit: Case B, P5r(0.3) economics E-E (phi=0.5, r=1.0) took 120.4 s wall-clock **including PuLP model build**. HiGHS still reported `Optimal`. The residual-value treatments add 4 binaries per scenario and are by far the slowest solves (Case A economics block 535 s, Case B 379 s).

## B. Clarifications (the protocol was silent or ambiguous; resolved as below, and not tuned to results)
1. **Secondary "refusal_base" acceptance.** The protocol fixes the base set as independent refusal q=0.3 but does not say how the stresses combine with it. Implemented as: S1 to S3 distribution shifts layered on top of independent q=0.3; S4 left unchanged (correlated q=0.3). This analysis is labelled secondary/exploratory everywhere.
2. **Frontier "P5 (fixed)".** This is the integer-air P5 (203 / 63 in Case A), consistent with `integer_air: true`. The continuous published P5 is used only in the reproduction checks and the secondary v1_original_S4 analysis.
3. **Economics comparators.** P2 and P2+ are *fixed* rules, as the protocol says (`comparators_fixed`). Under acquisition treatments they are therefore charged the purchase value of their fixed air quantities. This makes "treated − P2" large and partly mechanical: the rules are not allowed to react to the treatment. Read "treated − untreated" and "diversion changed" as the main economics outputs.

## C. Additions (not pre-registered; labelled exploratory)
- **Domino stage 5 "value of one extra truck slot".** Case B P5r(0.3) re-solved with 4 slots instead of 3; difference in in-sample objective = AED 5,376. Display statistic only; no acceptance claim depends on it.
- **Domino stage 8 headline value.** This is P(drill kits short in ≥1 week) under the recommended plan (Monte Carlo). The plan-date first-short week is null for drill kits (never short on plan dates), so it moved into the stage inputs.

## D. Reproduction notes (not deviations)
- All 9 reproduction checks passed exactly: P5 published mean 79,654.32, P0 202,220, P4 50,644, P5r(0.3) mean 107,383.18, and the policies.
- **Integer P6 (CVaR90) air quantities differ slightly from the review run:** drill 280 / LED 180 here, against 282 / 177 in `review_results.json`. Same HiGHS 1.16.0 and the same default MIP gap of 1e-4. The CVaR objective is flat in air quantity, so the solver can stop at slightly different near-optimal values. Mean 81,189 vs 81,217. Diversion set identical (K1, K3, K4).

## E. Post-run export changes (no experiment re-run, no number changed)
- Domino stages 1 and 2: `fill_from` keys rewritten to the data agent's final columnar signal schema (`signal/chokepoints_daily.json`, portid `chokepoint6`, `series[].ma7.n_total`; `signal/detection.json` `alerts[].five_dates`). Formula text now says "fixed 2019–2022 seasonal baseline". Re-exported with `python -m atc.experiments.run_all --export-only` from the same `raw_results.json`. The export checks that the protocol SHA matches.

## F. Criterion behaviour worth knowing (recorded, NOT changed)
- **v2 (iii) floor of 0.70 per-SKU fill is unreachable for Case A tile adhesive** for any plan that diverts at most one adhesive box. Adhesive fill is 68.7% for P2+, P4, P5 and P6, and 51.5% for P2. Every Case A policy therefore fails v2 (iii), including the plan that is itself reference H (P2+). This is a property of the pre-registered criterion and stands as written.
- **v1 (iii)** fails in 7 of 8 policy × case cells, always on LED fill against P2's LED fill. This is the same mechanism as in the original review: P2 over-protects LED.

## G. Post-hoc interpretation correction (added 2026-12-10; no result, hash, seed or criterion changed)
Written after the results and after the site was published. This corrects **wording only**; section F above is kept
unchanged as the original record.
- **What was wrong.** Section F and the hand-written summary in `engine/RESULTS.md` (item 3) said the v2 (iii)
  0.70 per-SKU floor is "unreachable" for Case A tile adhesive. That overstated it. Section F's own qualifier
  ("for any plan that diverts at most one adhesive box") is the accurate part.
- **What the exports show.** In `engine/RESULTS.md` section 2A, the service-first plan P3 (lexicographic: fewest unit-weeks
  short, then cost) diverts K2, K3 and K5 and reaches adhesive fill 77.9% (drill 74.2%, LED 85.1%), above 0.70. The four
  primary Case A optimiser variants (P5, P6, P5r(0.3), P6r(0.3)) reach 68.7% or 51.5% and miss the floor; P2+ is at 68.7%
  and P2 at 51.5%.
- **What P3 does and does not show.** P3 costs more on the modelled objective (mean 110,254 against 79,656 for P5, with CVaR95
  255,263 against 157,196). P3 is not one of the 16 primary evaluations, and no claim is made that it passes the complete
  acceptance test. The comparison is a cost trade-off, not a tested causal proof of why the cost-minimising plans miss the floor.
- **Corrected in:** the hand-written summary in `engine/RESULTS.md` and the matching template string in
  `engine/atc/experiments/results_md.py` (checked: regenerating the file from `engine/results/raw_results.json`
  without the solver reproduces `RESULTS.md` byte for byte), and `deliverables/docs/decision-gap-journal.md` G5.
- **Unchanged:** protocol YAML and its SHA256, `raw_results.json`, every `site/data/model/*.json` export, seeds, thresholds
  and all 16 primary acceptance outcomes (all FAIL).
