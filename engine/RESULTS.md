# Against the Current - engine results (Protocol v2)

> All inputs ASSUMED, all outputs SIMULATED, for the FICTIONAL importer Meridian Gulf Trading LLC (KEZAD).
> These numbers show how the method behaves. They are not evidence of achievable savings.

## Summary (written by hand from the tables below; the run is deterministic and every figure is copied from them)

**Headline: no optimiser passes the pre-registered acceptance test, in either case, under v1 or v2.** All 16 primary
cells (P5, P6, P5r(0.3), P6r(0.3) x Case A/B x v1/v2) FAIL. They are reported as such (see protocol/DEVIATIONS.md s.F).

1. **Reproduction.** The original Case A reproduces exactly: published P5 mean 79,654, P0 202,220, P4 50,644, P2 and
   P2+ policies, and the Case A P5r(0.3) plan (K1,K4,K5; 269/95) with mean 107,383. The published v1 pattern also
   reproduces (P5 stress 0/4, P6 3/4 with the original independent S4).
2. **Refusal frontier.** The label never reads `heuristic_better` anywhere. Case A, independent refusal: material at
   q=0-0.1, *not* material at q=0.2-0.4 (q* = 0.2 on the grid, 0.188 interpolated), material again from q=0.5.
   Case B, independent: q* = 0.4 (interpolated 0.382), but the sequence is non-monotone (not material at 0.4 and
   0.6, material elsewhere). Under correlated (vessel-group) refusal the optimiser is material at every q in both cases
   (about 6-12% in Case A, 7.5-9.2% in Case B).
   **Caveat that matters:** at high q the optimiser's edge comes from buying more drill air freight, up to the whole
   1,200 kg allotment. P2/P2+ keep submitting change-of-destination requests that get refused and do not adjust
   their air freight, because neither rule knows q. A refusal-aware *heuristic* was not in the protocol, so the
   right-hand side of the frontier overstates the gap against a planner who knows the refusal rate. The
   correlated-refusal result also depends on the ASSUMED vessel grouping: P2's two diversions in Case B (K1, K5)
   share vessel VSL-N1, so one refusal kills both.
3. **Acceptance.** v1 (iii) fails in 7 of 8 cells on LED fill against P2. v2 (iii) fails for every one of the four primary Case A optimiser variants,
   because none of them reaches the 0.70 adhesive floor (the four primary optimisers sit at 51.5% or 68.7%; P2+ sits at 68.7%).
   The floor is reachable in principle: the service-first plan P3 reaches 77.9% adhesive (drill 74.2%, LED 85.1%) by diverting
   both adhesive boxes, at higher modelled cost; P3 is not one of the 16 primary evaluations and was not run through the full acceptance test. Closest to passing: **Case B
   P5r(0.3) under v2** passes (i) (advantage 6.32% vs P2+), (ii) (CVaR ratio 0.821) and (iii), but fails (iv)
   robustness: it holds in S1 and S4, not in S2 (longer closure) or S3 (demand CV 0.5). Case B P5 passes v2 (i)-(iii)
   and fails (iv) 1/4.
4. **Economics (separate experiments).** Charging the purchase value of air-freighted units (E-A; E-C at phi=0
   and 0.5) drives optimiser air freight to zero, or near zero (13 drill kits for Case A P5r at phi=0.5). A residual
   value of up to r=1 (E-D) does not bring it back. Only phi=1 (air fully replaces a future PO) restores the untreated
   plan, exactly. Terminal-backlog treatment alone *raises* air freight (Case A P5: 253/220 vs 203/63). **Diversion
   choice:** unchanged in all Case A treatments for both optimisers. In Case B it changes whenever acquisition is
   charged (P5 K3,K5 -> K1,K4; P5r K2,K5 -> K1,K5) and under terminal backlog for P5 (K1,K4).
5. **Penalties and convergence.** Case A diversion (K1,K3,K4) is stable across penalty x0.25-x2 and across all 24
   seed x S solves (OOS mean 79,645-80,101). Case B diversion is **not** stable: it flips between K1,K4 and K3,K5 with
   the penalty scale (x0.25-x0.5 vs x1-x2) and with the SAA seed (OOS 71,524-72,278, a near-tie). Air freight is a
   range, never a point: Case A drill 0-254 and LED 0-219 across penalty scales.
6. **Case B flagship, recommended under refusal risk (P5r(0.3), independent).** The plan diverts K2 and K5 and
   air-freights 307 drill kits. P2 diverts K1 and K5 with air 200/300. In the 30%-refusal world it is cheaper than
   P2 by AED 2,809 +/- 416 (3.2% of P2's 88,310; cheaper in 77.3% of scenarios). Unlike Case A, it does **not**
   converge on the planner's diversion choice.

> All inputs ASSUMED, all outputs SIMULATED, for the FICTIONAL importer Meridian Gulf Trading LLC (KEZAD). These numbers show how the method behaves; they are not evidence of achievable savings.

- Protocol: `protocol/experiment_protocol_v2.yaml`, SHA256 `83adac84678b49cea1430c476235da21f4d99682398510637f318fe433bc504d` (frozen and committed before any v2 result). Deviations: `protocol/DEVIATIONS.md`.
- Evaluation N=10,000 (seed 2026); optimisation S=300 (seed 7); HiGHS time limit 120 s, threads 4. Runtime 1171 s.
- Environment: Python 3.12.3, numpy 2.5.5, PuLP 2.9.0, highspy 1.16.0, Linux-6.18.44-fc-v880-x86_64-with-glibc2.39.
- This file is generated by `engine/atc/experiments/results_md.py` from `engine/results/raw_results.json`.

## 1. Reproduction of the original Case A

| Check | Expected | Engine | Result |
|---|---|---|---|
| Published P5 policy, mean cost (seed 2026, N=10,000) | 79,654 +/- 1 | 79,654.32 | PASS |
| P0 deterministic plan total | 202,220 | 202,220 | PASS |
| P4 deterministic plan total | 50,644 | 50,644 | PASS |
| P5 continuous re-solve route | K1,K3,K4 | K1,K3,K4 | PASS |
| P5 continuous re-solve air | 202.29 / 62.91 | 202.29 / 62.91 | info |
| P2 policy | K1,K4,K5; A 200, C 300 | as expected | PASS |
| P2+ policy | K1,K2,K5; A 100, C 450 | as expected | PASS |
| P5r(0.3) Case A policy | K1,K4,K5; A 269, C 95 | drill 269, LED 95 | PASS |
| P5r(0.3) mean under 30% refusal | 107,383 +/- 1 | 107,383.18 | PASS |

## 2A. Base results - Case A

Case A - reproduction (3 SKUs, K1-K5, exactly as research/original/case.py). Base set: correlated delays, every COD accepted (q=0).

| Policy | Diverted | Air | Mean | CVaR95 | Fill | Fill A/B/C | vs P2 | vs P2+ |
|---|---|---|---|---|---|---|---|---|
| P0 | none | none | 232,144 | 544,151 | 50.2% | 49.0% / 51.5% / 48.9% | 137,089 +/- 2,101 | 141,126 +/- 2,081 |
| P2 | K1,K4,K5 | drill 200, LED 300 | 95,055 | 153,922 | 66.7% | 94.2% / 51.5% / 91.9% | 0 +/- 0 | 4,038 +/- 194 |
| P2+ | K1,K2,K5 | drill 100, LED 450 | 91,017 | 167,653 | 75.0% | 89.0% / 68.7% / 85.1% | -4,038 +/- 194 | 0 +/- 0 |
| P3 | K2,K3,K5 | drill 100, LED 450 | 110,254 | 255,263 | 78.9% | 74.2% / 77.9% / 85.1% | 15,199 +/- 635 | 19,237 +/- 548 |
| P4 | K1,K3,K4 | drill 100 | 82,102 | 177,499 | 72.3% | 86.2% / 68.7% / 76.2% | -12,953 +/- 324 | -8,915 +/- 179 |
| P5 | K1,K3,K4 | drill 203, LED 63 | 79,656 | 157,196 | 74.1% | 92.7% / 68.7% / 79.7% | -15,399 +/- 220 | -11,362 +/- 139 |
| P6 | K1,K3,K4 | drill 280, LED 180 | 81,189 | 145,315 | 75.9% | 95.6% / 68.7% / 85.4% | -13,866 +/- 186 | -9,828 +/- 191 |
| P5r(0.3,independent) | K1,K4,K5 | drill 269, LED 95 | 93,655 | 151,723 | 65.1% | 96.3% / 51.5% / 85.0% | -1,400 +/- 66 | 2,638 +/- 212 |
| P6r(0.3,independent) | K1,K4,K5 | drill 400 | 98,749 | 153,414 | 64.3% | 98.2% / 51.5% / 80.6% | 3,694 +/- 128 | 7,732 +/- 262 |
| P5r(0.3,correlated) | K3,K4,K5 | drill 400 | 88,574 | 166,676 | 74.4% | 93.3% / 68.7% / 80.6% | -6,481 +/- 229 | -2,444 +/- 217 |

## 2B. Base results - Case B

Case B - flagship (Case A + eligibility gate E0-E5, K6 inside Gulf, K7 carrier-imposed KF). Base set: correlated delays, every COD accepted (q=0).

| Policy | Diverted | Air | Mean | CVaR95 | Fill | Fill A/B/C | vs P2 | vs P2+ |
|---|---|---|---|---|---|---|---|---|
| P0 | none | none | 150,770 | 397,826 | 68.8% | 58.5% / 71.3% / 69.0% | 68,776 +/- 1,455 | 73,465 +/- 1,234 |
| P2 | K1,K5 | drill 200, LED 300 | 81,994 | 139,241 | 79.8% | 95.2% / 71.3% / 94.5% | 0 +/- 0 | 4,689 +/- 347 |
| P2+ | K2,K5 | drill 100, LED 200 | 77,305 | 182,306 | 87.7% | 84.5% / 87.0% / 92.2% | -4,689 +/- 347 | 0 +/- 0 |
| P3 | K3,K5 | drill 100, LED 200 | 77,305 | 182,306 | 87.7% | 84.5% / 87.0% / 92.2% | -4,689 +/- 347 | 0 +/- 0 |
| P4 | K3,K5 | drill 100 | 74,420 | 186,732 | 85.8% | 84.5% / 87.0% / 84.8% | -7,574 +/- 393 | -2,885 +/- 71 |
| P5 | K3,K5 | drill 226 | 71,523 | 161,299 | 86.7% | 91.5% / 87.0% / 84.8% | -10,470 +/- 246 | -5,782 +/- 156 |
| P6 | K1,K4 | drill 260 | 74,960 | 127,772 | 78.7% | 96.4% / 71.3% / 89.3% | -7,033 +/- 88 | -2,345 +/- 370 |
| P5r(0.3,independent) | K2,K5 | drill 307 | 72,416 | 149,669 | 87.1% | 94.4% / 87.0% / 84.8% | -9,577 +/- 196 | -4,889 +/- 248 |
| P6r(0.3,independent) | K4,K5 | drill 400 | 82,865 | 146,639 | 78.8% | 96.6% / 71.3% / 89.6% | 872 +/- 138 | 5,560 +/- 332 |
| P5r(0.3,correlated) | K3,K5 | drill 319 | 72,683 | 148,215 | 87.1% | 94.8% / 87.0% / 84.8% | -9,311 +/- 191 | -4,622 +/- 260 |

## 3. Acceptance (pre-registered)

Primary: base set = correlated delays, q=0; stresses S1 KF congestion, S2 longer closure, S3 demand CV 0.5, S4 correlated refusal q=0.3.

### Case A

| Policy | v1 (i) | v1 (ii) CVaR ratio | v1 (iii) | v1 (iv) | v1 | v2 H | v2 (i) adv | v2 (ii) ratio | v2 (iii) | v2 (iv) | v2 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P5 | PASS | PASS (1.021) | FAIL | FAIL (1/4) | **FAIL** | P2+ | PASS (12.48%) | PASS (0.938) | FAIL | PASS (3/4) | **FAIL** |
| P6 | PASS | PASS (0.944) | FAIL | PASS (4/4) | **FAIL** | P2+ | PASS (10.80%) | PASS (0.867) | FAIL | PASS (4/4) | **FAIL** |
| P5r(0.3,independent) | PASS | PASS (0.986) | FAIL | PASS (4/4) | **FAIL** | P2+ | FAIL (-2.90%) | PASS (0.905) | FAIL | FAIL (1/4) | **FAIL** |
| P6r(0.3,independent) | FAIL | PASS (0.997) | FAIL | FAIL (1/4) | **FAIL** | P2+ | FAIL (-8.49%) | PASS (0.915) | FAIL | FAIL (0/4) | **FAIL** |

- P5 v1 (iii) fails on: C_LED 79.7% vs P2 91.9%
- P5 v2 (iii): SKUs below 0.70: B_adhes 68.7%; overall fill 74.1% vs H 75.0% (ok)
- P5 stress holds v1 {'S1': False, 'S2': False, 'S3': False, 'S4': True}; v2 {'S1': False, 'S2': True, 'S3': True, 'S4': True}
- P6 v1 (iii) fails on: C_LED 85.4% vs P2 91.9%
- P6 v2 (iii): SKUs below 0.70: B_adhes 68.7%; overall fill 75.9% vs H 75.0% (ok)
- P6 stress holds v1 {'S1': True, 'S2': True, 'S3': True, 'S4': True}; v2 {'S1': True, 'S2': True, 'S3': True, 'S4': True}
- P5r(0.3,independent) v1 (iii) fails on: C_LED 85.0% vs P2 91.9%
- P5r(0.3,independent) v2 (iii): SKUs below 0.70: B_adhes 51.5%; overall fill 65.1% vs H 75.0% (fails)
- P5r(0.3,independent) stress holds v1 {'S1': True, 'S2': True, 'S3': True, 'S4': True}; v2 {'S1': False, 'S2': False, 'S3': False, 'S4': True}
- P6r(0.3,independent) v1 (iii) fails on: C_LED 80.6% vs P2 91.9%
- P6r(0.3,independent) v2 (iii): SKUs below 0.70: B_adhes 51.5%; overall fill 64.3% vs H 75.0% (fails)
- P6r(0.3,independent) stress holds v1 {'S1': False, 'S2': False, 'S3': False, 'S4': True}; v2 {'S1': False, 'S2': False, 'S3': False, 'S4': False}

Secondary (pre-declared, exploratory) - base = independent refusal q=0.3, Case A: P5: v1 FAIL, v2 FAIL (v2 i adv -4.67%, iv 1/4); P6: v1 FAIL, v2 FAIL (v2 i adv -2.09%, iv 1/4); P5r(0.3,independent): v1 FAIL, v2 FAIL (v2 i adv 1.44%, iv 1/4); P6r(0.3,independent): v1 FAIL, v2 FAIL (v2 i adv -1.27%, iv 0/4)

Secondary - published v1 with the ORIGINAL S4 (independent 30% refusal), Case A: P5_published_cont: (i) PASS (ii) PASS (iii) FAIL (iv) 0/4 []; P6_published_cont: (i) PASS (ii) PASS (iii) FAIL (iv) 3/4 ['S1', 'S2', 'S3']; P5: (i) PASS (ii) PASS (iii) FAIL (iv) 0/4 []; P6: (i) PASS (ii) PASS (iii) FAIL (iv) 3/4 ['S1', 'S2', 'S3']

### Case B

| Policy | v1 (i) | v1 (ii) CVaR ratio | v1 (iii) | v1 (iv) | v1 | v2 H | v2 (i) adv | v2 (ii) ratio | v2 (iii) | v2 (iv) | v2 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P5 | PASS | FAIL (1.158) | FAIL | FAIL (1/4) | **FAIL** | P2+ | PASS (7.48%) | PASS (0.885) | PASS | FAIL (1/4) | **FAIL** |
| P6 | PASS | PASS (0.918) | FAIL | PASS (4/4) | **FAIL** | P2+ | PASS (3.03%) | PASS (0.701) | FAIL | PASS (4/4) | **FAIL** |
| P5r(0.3,independent) | PASS | FAIL (1.075) | FAIL | FAIL (2/4) | **FAIL** | P2+ | PASS (6.32%) | PASS (0.821) | PASS | FAIL (2/4) | **FAIL** |
| P6r(0.3,independent) | FAIL | FAIL (1.053) | PASS | FAIL (2/4) | **FAIL** | P2+ | FAIL (-7.19%) | PASS (0.804) | FAIL | FAIL (2/4) | **FAIL** |

- P5 v1 (iii) fails on: C_LED 84.8% vs P2 94.5%
- P5 stress holds v1 {'S1': False, 'S2': False, 'S3': False, 'S4': True}; v2 {'S1': False, 'S2': False, 'S3': False, 'S4': True}
- P6 v1 (iii) fails on: C_LED 89.3% vs P2 94.5%
- P6 v2 (iii): SKUs below 0.70: none; overall fill 78.7% vs H 87.7% (fails)
- P6 stress holds v1 {'S1': True, 'S2': True, 'S3': True, 'S4': True}; v2 {'S1': True, 'S2': True, 'S3': True, 'S4': True}
- P5r(0.3,independent) v1 (iii) fails on: C_LED 84.8% vs P2 94.5%
- P5r(0.3,independent) stress holds v1 {'S1': True, 'S2': False, 'S3': False, 'S4': True}; v2 {'S1': True, 'S2': False, 'S3': False, 'S4': True}
- P6r(0.3,independent) v2 (iii): SKUs below 0.70: none; overall fill 78.8% vs H 87.7% (fails)
- P6r(0.3,independent) stress holds v1 {'S1': True, 'S2': False, 'S3': False, 'S4': True}; v2 {'S1': True, 'S2': False, 'S3': False, 'S4': True}

Secondary (pre-declared, exploratory) - base = independent refusal q=0.3, Case B: P5: v1 FAIL, v2 FAIL (v2 i adv 2.12%, iv 1/4); P6: v1 FAIL, v2 FAIL (v2 i adv -0.11%, iv 1/4); P5r(0.3,independent): v1 FAIL, v2 FAIL (v2 i adv 3.18%, iv 1/4); P6r(0.3,independent): v1 FAIL, v2 FAIL (v2 i adv -0.30%, iv 2/4)

## 4. Refusal frontier

P5r(q)/P6r(q) re-optimised at every q (S=300, seed 7); evaluated with the same refusal model and q (N=10,000, seed 2026). Best heuristic = lower mean of P2 and P2+. Label: optimiser_material if P5r beats it with CI excluding 0 and by >= 2%.

### Case A, independent refusal - q* (grid) = 0.2, q* (interpolated) = 0.188

| q | P5r diverts | P5r air | P6r | P2 | P2+ | P5 (fixed) | P5r | P6r | best H | P5r - H | rel adv | P6r - H | label |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | K1,K3,K4 | drill 203, LED 63 | K1,K3,K4 | drill 280, LED 180 | 95,055 | 91,017 | 79,656 | 79,656 | 81,189 | P2+ | -11,362 +/- 139 | 12.48% | -9,828 +/- 191 | optimiser_material |
| 0.1 | K1,K2,K4 | drill 252, LED 114 | K1,K4,K5 | drill 314, LED 129 | 97,981 | 97,497 | 90,743 | 90,395 | 98,121 | P2+ | -7,102 +/- 438 | 7.28% | 625 +/- 366 | optimiser_material |
| 0.2 | K2,K4,K5 | drill 392, LED 12 | K1,K4,K5 | drill 383, LED 25 | 103,084 | 105,775 | 102,779 | 101,736 | 104,649 | P2 | -1,348 +/- 495 | 1.31% | 1,565 +/- 219 | no_material_difference |
| 0.3 | K1,K4,K5 | drill 269, LED 95 | K1,K4,K5 | drill 400 | 108,951 | 114,309 | 114,035 | 107,383 | 110,338 | P2 | -1,568 +/- 123 | 1.44% | 1,386 +/- 272 | no_material_difference |
| 0.4 | K1,K4,K5 | drill 308, LED 138 | K1,K4,K5 | drill 400 | 115,824 | 123,444 | 125,463 | 113,863 | 116,106 | P2 | -1,961 +/- 174 | 1.69% | 282 +/- 299 | no_material_difference |
| 0.5 | K1,K4,K5 | drill 316, LED 126 | K1,K4,K5 | drill 400 | 124,308 | 133,886 | 136,517 | 121,517 | 123,205 | P2 | -2,790 +/- 198 | 2.24% | -1,103 +/- 320 | optimiser_material |
| 0.6 | K1,K4,K5 | drill 336, LED 96 | K1,K4,K5 | drill 400 | 133,845 | 145,272 | 147,297 | 129,953 | 130,996 | P2 | -3,892 +/- 236 | 2.91% | -2,849 +/- 333 | optimiser_material |
| 0.7 | K1,K4,K5 | drill 348, LED 78 | K1,K4,K5 | drill 400 | 145,012 | 157,766 | 158,596 | 139,703 | 140,222 | P2 | -5,309 +/- 258 | 3.66% | -4,790 +/- 338 | optimiser_material |
| 0.8 | K1,K4,K5 | drill 368, LED 48 | K1,K2,K5 | drill 400 | 157,827 | 171,380 | 169,774 | 150,747 | 155,758 | P2 | -7,080 +/- 284 | 4.49% | -2,069 +/- 442 | optimiser_material |
| 0.9 | K1,K4,K5 | drill 394, LED 9 | K1,K2,K5 | drill 400 | 172,090 | 186,077 | 181,631 | 162,630 | 165,339 | P2 | -9,459 +/- 296 | 5.50% | -6,750 +/- 380 | optimiser_material |
| 1.0 | none | drill 400 | none | drill 400 | 187,338 | 201,276 | 192,815 | 175,319 | 175,319 | P2 | -12,019 +/- 255 | 6.42% | -12,019 +/- 255 | optimiser_material |

### Case A, correlated refusal - q* (grid) = None, q* (interpolated) = -

| q | P5r diverts | P5r air | P6r | P2 | P2+ | P5 (fixed) | P5r | P6r | best H | P5r - H | rel adv | P6r - H | label |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | K1,K3,K4 | drill 203, LED 63 | K1,K3,K4 | drill 280, LED 180 | 95,055 | 91,017 | 79,656 | 79,656 | 81,189 | P2+ | -11,362 +/- 139 | 12.48% | -9,828 +/- 191 | optimiser_material |
| 0.1 | K1,K3,K4 | drill 241, LED 113 | K3,K4,K5 | drill 400 | 102,135 | 102,055 | 90,912 | 90,599 | 94,693 | P2+ | -11,456 +/- 451 | 11.23% | -7,362 +/- 536 | optimiser_material |
| 0.2 | K3,K4,K5 | drill 398, LED 3 | K3,K4,K5 | drill 400 | 109,478 | 112,921 | 102,054 | 101,461 | 101,471 | P2 | -8,017 +/- 397 | 7.32% | -8,007 +/- 398 | optimiser_material |
| 0.3 | K3,K4,K5 | drill 400 | K3,K4,K5 | drill 400 | 117,508 | 123,970 | 113,282 | 108,829 | 108,829 | P2 | -8,679 +/- 444 | 7.39% | -8,679 +/- 444 | optimiser_material |
| 0.4 | K3,K4,K5 | drill 400 | K3,K4,K5 | drill 400 | 126,086 | 135,179 | 124,708 | 116,811 | 116,811 | P2 | -9,274 +/- 464 | 7.36% | -9,274 +/- 464 | optimiser_material |
| 0.5 | K3,K4,K5 | drill 400 | K3,K4,K5 | drill 400 | 134,672 | 145,729 | 135,823 | 125,029 | 125,029 | P2 | -9,643 +/- 469 | 7.16% | -9,643 +/- 469 | optimiser_material |
| 0.6 | K3,K4,K5 | drill 400 | K3,K4,K5 | drill 400 | 144,760 | 157,354 | 147,726 | 134,396 | 134,396 | P2 | -10,364 +/- 463 | 7.16% | -10,364 +/- 463 | optimiser_material |
| 0.7 | K3,K4,K5 | drill 400 | K3,K4,K5 | drill 400 | 154,674 | 168,387 | 158,923 | 143,764 | 143,764 | P2 | -10,910 +/- 444 | 7.05% | -10,910 +/- 444 | optimiser_material |
| 0.8 | K3,K4,K5 | drill 400 | K3,K4,K5 | drill 400 | 165,236 | 179,623 | 170,360 | 153,907 | 153,907 | P2 | -11,329 +/- 405 | 6.86% | -11,329 +/- 405 | optimiser_material |
| 0.9 | K3,K4,K5 | drill 400 | K3,K4,K5 | drill 400 | 176,052 | 190,453 | 181,549 | 164,296 | 164,296 | P2 | -11,756 +/- 345 | 6.68% | -11,756 +/- 345 | optimiser_material |
| 1.0 | none | drill 400 | none | drill 400 | 187,338 | 201,276 | 192,815 | 175,319 | 175,319 | P2 | -12,019 +/- 255 | 6.42% | -12,019 +/- 255 | optimiser_material |

### Case B, independent refusal - q* (grid) = 0.4, q* (interpolated) = 0.382

| q | P5r diverts | P5r air | P6r | P2 | P2+ | P5 (fixed) | P5r | P6r | best H | P5r - H | rel adv | P6r - H | label |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | K3,K5 | drill 226 | K1,K4 | drill 260 | 81,994 | 77,305 | 71,523 | 71,523 | 74,960 | P2+ | -5,782 +/- 156 | 7.48% | -2,345 +/- 370 | optimiser_material |
| 0.1 | K2,K5 | drill 247 | K2,K5 | drill 400 | 83,350 | 82,980 | 76,614 | 76,440 | 78,954 | P2+ | -6,541 +/- 189 | 7.88% | -4,026 +/- 362 | optimiser_material |
| 0.2 | K2,K5 | drill 273 | K4,K5 | drill 400 | 85,652 | 88,586 | 81,479 | 81,134 | 86,393 | P2 | -4,518 +/- 406 | 5.27% | 741 +/- 286 | optimiser_material |
| 0.3 | K2,K5 | drill 307 | K4,K5 | drill 400 | 88,310 | 94,123 | 86,437 | 85,500 | 88,573 | P2 | -2,809 +/- 416 | 3.18% | 263 +/- 351 | optimiser_material |
| 0.4 | K2,K5 | drill 326 | K4,K5 | drill 400 | 91,186 | 99,495 | 91,193 | 89,596 | 91,005 | P2 | -1,590 +/- 437 | 1.74% | -181 +/- 399 | no_material_difference |
| 0.5 | K1,K5 | drill 247, LED 22 | K4,K5 | drill 400 | 94,901 | 105,174 | 96,257 | 92,426 | 93,893 | P2 | -2,475 +/- 106 | 2.61% | -1,008 +/- 437 | optimiser_material |
| 0.6 | K2,K5 | drill 372, LED 42 | K1,K5 | drill 400 | 99,233 | 110,663 | 101,158 | 97,441 | 97,841 | P2 | -1,792 +/- 438 | 1.81% | -1,392 +/- 240 | no_material_difference |
| 0.7 | K2,K5 | drill 378, LED 33 | K1,K5 | drill 400 | 104,178 | 116,295 | 106,114 | 101,320 | 101,114 | P2 | -2,858 +/- 422 | 2.74% | -3,064 +/- 251 | optimiser_material |
| 0.8 | K2,K5 | drill 390, LED 15 | K2,K5 | drill 400 | 109,885 | 122,108 | 111,356 | 105,226 | 105,240 | P2 | -4,659 +/- 403 | 4.24% | -4,645 +/- 406 | optimiser_material |
| 0.9 | K1,K5 | drill 384, LED 24 | K2,K5 | drill 400 | 116,073 | 127,649 | 116,283 | 108,566 | 108,959 | P2 | -7,507 +/- 240 | 6.47% | -7,114 +/- 354 | optimiser_material |
| 1.0 | none | drill 400 | none | drill 400 | 122,656 | 133,281 | 121,242 | 112,728 | 112,728 | P2 | -9,927 +/- 244 | 8.09% | -9,927 +/- 244 | optimiser_material |

### Case B, correlated refusal - q* (grid) = None, q* (interpolated) = -

| q | P5r diverts | P5r air | P6r | P2 | P2+ | P5 (fixed) | P5r | P6r | best H | P5r - H | rel adv | P6r - H | label |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | K3,K5 | drill 226 | K1,K4 | drill 260 | 81,994 | 77,305 | 71,523 | 71,523 | 74,960 | P2+ | -5,782 +/- 156 | 7.48% | -2,345 +/- 370 | optimiser_material |
| 0.1 | K3,K5 | drill 247 | K1,K4 | drill 400 | 85,899 | 82,824 | 76,392 | 76,290 | 84,148 | P2+ | -6,534 +/- 189 | 7.89% | 1,324 +/- 499 | optimiser_material |
| 0.2 | K3,K5 | drill 281 | K4,K5 | drill 400 | 89,934 | 88,367 | 81,327 | 80,901 | 86,209 | P2+ | -7,466 +/- 242 | 8.45% | -2,158 +/- 481 | optimiser_material |
| 0.3 | K3,K5 | drill 319 | K4,K5 | drill 400 | 93,831 | 93,766 | 86,108 | 85,177 | 88,298 | P2+ | -8,589 +/- 302 | 9.16% | -5,468 +/- 519 | optimiser_material |
| 0.4 | K3,K5 | drill 340 | K4,K5 | drill 400 | 97,858 | 99,404 | 91,114 | 89,452 | 90,806 | P2 | -8,406 +/- 256 | 8.59% | -7,052 +/- 397 | optimiser_material |
| 0.5 | K3,K5 | drill 359, LED 32 | K4,K5 | drill 400 | 101,937 | 105,029 | 96,098 | 93,506 | 93,629 | P2 | -8,431 +/- 279 | 8.27% | -8,308 +/- 403 | optimiser_material |
| 0.6 | K4,K5 | drill 383 | K4,K5 | drill 400 | 106,319 | 110,885 | 101,304 | 97,022 | 97,033 | P2 | -9,297 +/- 379 | 8.74% | -9,285 +/- 395 | optimiser_material |
| 0.7 | K4,K5 | drill 400 | K3,K4 | drill 400 | 110,235 | 116,342 | 106,150 | 100,480 | 105,116 | P2 | -9,756 +/- 376 | 8.85% | -5,119 +/- 661 | optimiser_material |
| 0.8 | K4,K5 | drill 400 | K3,K4 | drill 400 | 114,280 | 121,957 | 111,136 | 104,115 | 107,563 | P2 | -10,165 +/- 351 | 8.89% | -6,717 +/- 593 | optimiser_material |
| 0.9 | K4,K5 | drill 400 | K4,K5 | drill 400 | 118,454 | 127,592 | 116,169 | 108,230 | 108,230 | P2 | -10,225 +/- 312 | 8.63% | -10,225 +/- 312 | optimiser_material |
| 1.0 | none | drill 400 | none | drill 400 | 122,656 | 133,281 | 121,242 | 112,728 | 112,728 | P2 | -9,927 +/- 244 | 8.09% | -9,927 +/- 244 | optimiser_material |

## 5. Economics treatments (separate experiments)

### Case A, optimiser P5 (world q=0.0, independent); untreated plan K1,K3,K4 | drill 203, LED 63

| Exp | Treatment | Diverts | Air | Diversion changed | Mean | CVaR95 | Fill | P2 mean | P2+ mean | treated - P2 | treated - untreated |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E-A | E-A acquisition only (phi=0) | K1,K3,K4 | none | no | 90,234 | 201,782 | 71.1% | 163,055 | 143,017 | -72,821 +/- 451 | -43,951 +/- 324 |
| E-B | E-B terminal backlog only (+2 wk) | K1,K3,K4 | drill 253, LED 220 | no | 100,857 | 221,192 | 76.2% | 113,354 | 113,662 | -12,497 +/- 289 | -2,852 +/- 154 |
| E-C | E-C PO-replacement phi=0.0 | K1,K3,K4 | none | no | 90,234 | 201,782 | 71.1% | 163,055 | 143,017 | -72,821 +/- 451 | -43,951 +/- 324 |
| E-C | E-C PO-replacement phi=0.5 | K1,K3,K4 | none | no | 90,234 | 201,782 | 71.1% | 129,055 | 117,017 | -38,821 +/- 451 | -16,686 +/- 324 |
| E-C | E-C PO-replacement phi=1.0 | K1,K3,K4 | drill 203, LED 63 | no | 79,656 | 157,196 | 74.1% | 95,055 | 91,017 | -15,399 +/- 220 | 0 +/- 0 |
| E-D | E-D residual r=0.0 | K1,K3,K4 | none | no | 90,234 | 201,782 | 71.1% | 163,055 | 143,017 | -72,821 +/- 451 | -43,951 +/- 324 |
| E-D | E-D residual r=0.5 | K1,K3,K4 | none | no | 90,234 | 201,782 | 71.1% | 160,100 | 141,047 | -69,866 +/- 431 | -41,545 +/- 301 |
| E-D | E-D residual r=1.0 | K1,K3,K4 | none | no | 90,234 | 201,782 | 71.1% | 157,145 | 139,077 | -66,911 +/- 440 | -39,138 +/- 317 |
| E-E | E-E combined phi=0.0 r=0.0 +2wk | K1,K3,K4 | none | no | 128,375 | 305,113 | 71.1% | 181,354 | 165,662 | -52,979 +/- 693 | -29,864 +/- 472 |
| E-E | E-E combined phi=0.0 r=0.5 +2wk | K1,K3,K4 | none | no | 128,375 | 305,113 | 71.1% | 178,399 | 163,692 | -50,024 +/- 661 | -27,458 +/- 431 |
| E-E | E-E combined phi=0.0 r=1.0 +2wk | K1,K3,K4 | none | no | 128,375 | 305,113 | 71.1% | 175,444 | 161,722 | -47,069 +/- 647 | -25,052 +/- 415 |
| E-E | E-E combined phi=0.5 r=0.0 +2wk | K1,K3,K4 | drill 92 | no | 124,838 | 285,394 | 72.2% | 147,354 | 139,662 | -22,516 +/- 532 | -6,136 +/- 267 |
| E-E | E-E combined phi=0.5 r=0.5 +2wk | K1,K3,K4 | drill 97 | no | 124,643 | 284,465 | 72.3% | 145,876 | 138,677 | -21,233 +/- 514 | -5,128 +/- 242 |
| E-E | E-E combined phi=0.5 r=1.0 +2wk | K1,K3,K4 | drill 103 | no | 124,429 | 283,374 | 72.4% | 144,399 | 137,692 | -19,970 +/- 499 | -4,139 +/- 223 |
| E-E | E-E combined phi=1.0 r=0.0 +2wk | K1,K3,K4 | drill 253, LED 220 | no | 100,857 | 221,192 | 76.2% | 113,354 | 113,662 | -12,497 +/- 289 | -2,852 +/- 154 |
| E-E | E-E combined phi=1.0 r=0.5 +2wk | K1,K3,K4 | drill 253, LED 220 | no | 100,857 | 221,192 | 76.2% | 113,354 | 113,662 | -12,497 +/- 289 | -2,852 +/- 154 |
| E-E | E-E combined phi=1.0 r=1.0 +2wk | K1,K3,K4 | drill 253, LED 220 | no | 100,857 | 221,192 | 76.2% | 113,354 | 113,662 | -12,497 +/- 289 | -2,852 +/- 154 |

### Case A, optimiser P5r(0.3,independent) (world q=0.3, independent); untreated plan K1,K4,K5 | drill 269, LED 95

| Exp | Treatment | Diverts | Air | Diversion changed | Mean | CVaR95 | Fill | P2 mean | P2+ mean | treated - P2 | treated - untreated |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E-A | E-A acquisition only (phi=0) | K1,K4,K5 | none | no | 122,121 | 330,342 | 59.1% | 176,951 | 166,309 | -54,830 +/- 433 | -58,212 +/- 489 |
| E-B | E-B terminal backlog only (+2 wk) | K1,K4,K5 | drill 282, LED 177 | no | 128,700 | 342,927 | 63.8% | 130,233 | 139,745 | -1,533 +/- 176 | -1,536 +/- 65 |
| E-C | E-C PO-replacement phi=0.0 | K1,K4,K5 | none | no | 122,121 | 330,342 | 59.1% | 176,951 | 166,309 | -54,830 +/- 433 | -58,212 +/- 489 |
| E-C | E-C PO-replacement phi=0.5 | K1,K4,K5 | drill 13 | no | 122,195 | 327,836 | 59.3% | 142,951 | 140,309 | -20,756 +/- 410 | -21,663 +/- 465 |
| E-C | E-C PO-replacement phi=1.0 | K1,K4,K5 | drill 269, LED 95 | no | 107,383 | 259,808 | 62.8% | 108,951 | 114,309 | -1,568 +/- 123 | 0 +/- 0 |
| E-D | E-D residual r=0.0 | K1,K4,K5 | none | no | 122,121 | 330,342 | 59.1% | 176,951 | 166,309 | -54,830 +/- 433 | -58,212 +/- 489 |
| E-D | E-D residual r=0.5 | K1,K4,K5 | none | no | 122,121 | 330,342 | 59.1% | 174,063 | 164,353 | -51,942 +/- 418 | -53,078 +/- 461 |
| E-D | E-D residual r=1.0 | K1,K4,K5 | none | no | 122,121 | 330,342 | 59.1% | 171,176 | 162,397 | -49,054 +/- 432 | -47,944 +/- 490 |
| E-E | E-E combined phi=0.0 r=0.0 +2wk | K1,K4,K5 | none | no | 160,884 | 443,391 | 59.1% | 198,233 | 191,745 | -37,349 +/- 561 | -42,302 +/- 639 |
| E-E | E-E combined phi=0.0 r=0.5 +2wk | K1,K4,K5 | none | no | 160,884 | 443,391 | 59.1% | 195,345 | 189,789 | -34,461 +/- 527 | -37,168 +/- 574 |
| E-E | E-E combined phi=0.0 r=1.0 +2wk | K1,K4,K5 | none | no | 160,884 | 443,391 | 59.1% | 192,458 | 187,833 | -31,574 +/- 516 | -32,034 +/- 552 |
| E-E | E-E combined phi=0.5 r=0.0 +2wk | K1,K4,K5 | drill 115 | no | 156,018 | 413,812 | 60.5% | 164,233 | 165,745 | -8,214 +/- 311 | -10,692 +/- 368 |
| E-E | E-E combined phi=0.5 r=0.5 +2wk | K1,K4,K5 | drill 122 | no | 155,740 | 412,269 | 60.5% | 162,789 | 164,767 | -7,049 +/- 287 | -8,404 +/- 331 |
| E-E | E-E combined phi=0.5 r=1.0 +2wk | K1,K4,K5 | drill 133 | no | 155,445 | 409,922 | 60.6% | 161,345 | 163,789 | -5,900 +/- 263 | -6,132 +/- 301 |
| E-E | E-E combined phi=1.0 r=0.0 +2wk | K1,K4,K5 | drill 282, LED 177 | no | 128,700 | 342,927 | 63.8% | 130,233 | 139,745 | -1,533 +/- 176 | -1,536 +/- 65 |
| E-E | E-E combined phi=1.0 r=0.5 +2wk | K1,K4,K5 | drill 282, LED 177 | no | 128,700 | 342,927 | 63.8% | 130,233 | 139,745 | -1,533 +/- 176 | -1,536 +/- 65 |
| E-E | E-E combined phi=1.0 r=1.0 +2wk | K1,K4,K5 | drill 282, LED 177 | no | 128,700 | 342,927 | 63.8% | 130,233 | 139,745 | -1,533 +/- 176 | -1,536 +/- 65 |

### Case B, optimiser P5 (world q=0.0, independent); untreated plan K3,K5 | drill 226

| Exp | Treatment | Diverts | Air | Diversion changed | Mean | CVaR95 | Fill | P2 mean | P2+ mean | treated - P2 | treated - untreated |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E-A | E-A acquisition only (phi=0) | K1,K4 | none | yes | 74,878 | 156,979 | 77.2% | 149,994 | 114,305 | -75,116 +/- 272 | -53,145 +/- 241 |
| E-B | E-B terminal backlog only (+2 wk) | K1,K4 | drill 142 | yes | 80,396 | 190,466 | 78.2% | 89,694 | 88,579 | -9,298 +/- 173 | -1,470 +/- 381 |
| E-C | E-C PO-replacement phi=0.0 | K1,K4 | none | yes | 74,878 | 156,979 | 77.2% | 149,994 | 114,305 | -75,116 +/- 272 | -53,145 +/- 241 |
| E-C | E-C PO-replacement phi=0.5 | K1,K4 | none | yes | 74,878 | 156,979 | 77.2% | 115,994 | 95,805 | -41,116 +/- 272 | -24,895 +/- 241 |
| E-C | E-C PO-replacement phi=1.0 | K3,K5 | drill 226 | no | 71,523 | 161,299 | 86.7% | 81,994 | 77,305 | -10,470 +/- 246 | 0 +/- 0 |
| E-D | E-D residual r=0.0 | K1,K4 | none | yes | 74,878 | 156,979 | 77.2% | 149,994 | 114,305 | -75,116 +/- 272 | -53,145 +/- 241 |
| E-D | E-D residual r=0.5 | K1,K4 | none | yes | 74,878 | 156,979 | 77.2% | 130,003 | 105,176 | -55,125 +/- 273 | -38,844 +/- 319 |
| E-D | E-D residual r=1.0 | K1,K4 | none | yes | 74,878 | 156,979 | 77.2% | 110,013 | 96,047 | -35,135 +/- 399 | -24,543 +/- 491 |
| E-E | E-E combined phi=0.0 r=0.0 +2wk | K1,K4 | none | yes | 85,957 | 224,762 | 77.2% | 157,694 | 125,579 | -71,737 +/- 374 | -52,408 +/- 351 |
| E-E | E-E combined phi=0.0 r=0.5 +2wk | K1,K4 | none | yes | 85,957 | 224,762 | 77.2% | 137,704 | 116,450 | -51,747 +/- 327 | -38,107 +/- 399 |
| E-E | E-E combined phi=0.0 r=1.0 +2wk | K1,K4 | none | yes | 85,957 | 224,762 | 77.2% | 117,714 | 107,321 | -31,756 +/- 398 | -23,806 +/- 538 |
| E-E | E-E combined phi=0.5 r=0.0 +2wk | K1,K4 | none | yes | 85,957 | 224,762 | 77.2% | 123,694 | 107,079 | -37,737 +/- 374 | -24,158 +/- 351 |
| E-E | E-E combined phi=0.5 r=0.5 +2wk | K1,K4 | none | yes | 85,957 | 224,762 | 77.2% | 113,699 | 102,515 | -27,742 +/- 336 | -17,008 +/- 360 |
| E-E | E-E combined phi=0.5 r=1.0 +2wk | K1,K4 | none | yes | 85,957 | 224,762 | 77.2% | 103,704 | 97,950 | -17,747 +/- 327 | -9,857 +/- 399 |
| E-E | E-E combined phi=1.0 r=0.0 +2wk | K1,K4 | drill 142 | yes | 80,396 | 190,466 | 78.2% | 89,694 | 88,579 | -9,298 +/- 173 | -1,470 +/- 381 |
| E-E | E-E combined phi=1.0 r=0.5 +2wk | K1,K4 | drill 142 | yes | 80,396 | 190,466 | 78.2% | 89,694 | 88,579 | -9,298 +/- 173 | -1,470 +/- 381 |
| E-E | E-E combined phi=1.0 r=1.0 +2wk | K1,K4 | drill 142 | yes | 80,396 | 190,466 | 78.2% | 89,694 | 88,579 | -9,298 +/- 173 | -1,470 +/- 381 |

### Case B, optimiser P5r(0.3,independent) (world q=0.3, independent); untreated plan K2,K5 | drill 307

| Exp | Treatment | Diverts | Air | Diversion changed | Mean | CVaR95 | Fill | P2 mean | P2+ mean | treated - P2 | treated - untreated |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E-A | E-A acquisition only (phi=0) | K1,K5 | none | yes | 90,251 | 255,184 | 74.4% | 156,310 | 131,123 | -66,059 +/- 386 | -71,999 +/- 559 |
| E-B | E-B terminal backlog only (+2 wk) | K2,K5 | drill 324 | no | 96,599 | 322,211 | 82.6% | 97,780 | 106,790 | -1,181 +/- 558 | -83 +/- 30 |
| E-C | E-C PO-replacement phi=0.0 | K1,K5 | none | yes | 90,251 | 255,184 | 74.4% | 156,310 | 131,123 | -66,059 +/- 386 | -71,999 +/- 559 |
| E-C | E-C PO-replacement phi=0.5 | K1,K5 | none | yes | 90,251 | 255,184 | 74.4% | 122,310 | 112,623 | -32,059 +/- 386 | -33,624 +/- 559 |
| E-C | E-C PO-replacement phi=1.0 | K2,K5 | drill 307 | no | 85,500 | 226,641 | 82.5% | 88,310 | 94,123 | -2,809 +/- 416 | 0 +/- 0 |
| E-D | E-D residual r=0.0 | K1,K5 | none | yes | 90,251 | 255,184 | 74.4% | 156,310 | 131,123 | -66,059 +/- 386 | -71,999 +/- 559 |
| E-D | E-D residual r=0.5 | K1,K5 | none | yes | 90,251 | 255,184 | 74.4% | 136,641 | 121,994 | -46,390 +/- 375 | -49,279 +/- 591 |
| E-D | E-D residual r=1.0 | K1,K5 | none | yes | 90,251 | 255,184 | 74.4% | 116,973 | 112,865 | -26,722 +/- 470 | -26,558 +/- 726 |
| E-E | E-E combined phi=0.0 r=0.0 +2wk | K1,K5 | none | yes | 103,070 | 344,835 | 74.4% | 165,780 | 143,790 | -62,711 +/- 467 | -70,363 +/- 694 |
| E-E | E-E combined phi=0.0 r=0.5 +2wk | K1,K5 | none | yes | 103,070 | 344,835 | 74.4% | 146,112 | 134,661 | -43,042 +/- 419 | -47,642 +/- 702 |
| E-E | E-E combined phi=0.0 r=1.0 +2wk | K1,K5 | none | yes | 103,070 | 344,835 | 74.4% | 126,444 | 125,532 | -23,374 +/- 470 | -24,921 +/- 804 |
| E-E | E-E combined phi=0.5 r=0.0 +2wk | K1,K5 | none | yes | 103,070 | 344,835 | 74.4% | 131,780 | 125,290 | -28,711 +/- 467 | -31,988 +/- 694 |
| E-E | E-E combined phi=0.5 r=0.5 +2wk | K1,K5 | none | yes | 103,070 | 344,835 | 74.4% | 121,946 | 120,725 | -18,876 +/- 431 | -20,628 +/- 685 |
| E-E | E-E combined phi=0.5 r=1.0 +2wk | K1,K5 | drill 30 | yes | 103,190 | 338,704 | 74.7% | 112,112 | 116,161 | -8,922 +/- 368 | -9,147 +/- 674 |
| E-E | E-E combined phi=1.0 r=0.0 +2wk | K2,K5 | drill 324 | no | 96,599 | 322,211 | 82.6% | 97,780 | 106,790 | -1,181 +/- 558 | -83 +/- 30 |
| E-E | E-E combined phi=1.0 r=0.5 +2wk | K2,K5 | drill 324 | no | 96,599 | 322,211 | 82.6% | 97,780 | 106,790 | -1,181 +/- 558 | -83 +/- 30 |
| E-E | E-E combined phi=1.0 r=1.0 +2wk | K2,K5 | drill 324 | no | 96,599 | 322,211 | 82.6% | 97,780 | 106,790 | -1,181 +/- 558 | -83 +/- 30 |

## 6. Stress scenarios (policies fixed as decided)

### Case A (mean / CVaR95)

| Policy | S1 KF congestion | S2 longer closure | S3 demand CV 0.5 | S4 corr. refusal 0.3 |
|---|---|---|---|---|
| P2 | 111,410 / 197,742 | 113,467 / 168,512 | 108,480 / 198,250 | 117,508 / 316,303 |
| P2+ | 112,562 / 218,624 | 110,929 / 189,908 | 107,545 / 219,428 | 123,970 / 367,993 |
| P5 | 99,731 / 207,704 | 97,821 / 184,573 | 96,536 / 212,915 | 113,282 / 308,841 |
| P6 | 96,826 / 189,123 | 96,157 / 168,733 | 96,074 / 195,675 | 110,525 / 286,313 |
| P5r(0.3,independent) | 109,534 / 193,688 | 112,067 / 166,069 | 106,260 / 192,865 | 114,984 / 304,809 |
| P6r(0.3,independent) | 111,625 / 185,535 | 117,161 / 166,768 | 109,250 / 189,069 | 115,947 / 282,105 |

### Case B (mean / CVaR95)

| Policy | S1 KF congestion | S2 longer closure | S3 demand CV 0.5 | S4 corr. refusal 0.3 |
|---|---|---|---|---|
| P2 | 94,219 / 170,235 | 99,262 / 156,800 | 92,003 / 172,608 | 93,831 / 245,360 |
| P2+ | 94,413 / 217,784 | 105,578 / 219,654 | 92,075 / 236,250 | 93,766 / 263,753 |
| P5 | 85,330 / 193,145 | 94,665 / 194,807 | 84,329 / 207,915 | 86,108 / 240,153 |
| P6 | 86,236 / 162,286 | 90,078 / 145,122 | 84,482 / 163,924 | 87,782 / 217,928 |
| P5r(0.3,independent) | 83,390 / 177,001 | 91,595 / 179,995 | 83,962 / 192,185 | 85,164 / 223,838 |
| P6r(0.3,independent) | 91,015 / 165,035 | 101,461 / 169,609 | 91,967 / 180,766 | 88,298 / 194,819 |

## 7. Penalty sensitivity (all penalties scaled; P5 and P2+ re-decided)

### Case A

| Penalty x | P5 diverts | P5 air | P2+ diverts | P2+ air | P2 mean | P2+ mean | P5 mean | P5 - P2 |
|---|---|---|---|---|---|---|---|---|
| x0.25 | K1,K3,K4 | none | K1,K2,K5 | drill 100 | 63,443 | 49,856 | 44,004 | -19,439 +/- 119 |
| x0.5 | K1,K3,K4 | drill 90 | K1,K2,K5 | drill 100, LED 450 | 73,981 | 71,401 | 58,248 | -15,732 +/- 171 |
| x1.0 | K1,K3,K4 | drill 203, LED 63 | K1,K2,K5 | drill 100, LED 450 | 95,055 | 91,017 | 79,656 | -15,399 +/- 220 |
| x2.0 | K1,K3,K4 | drill 254, LED 219 | K1,K2,K5 | drill 100, LED 450 | 137,204 | 130,249 | 110,219 | -26,985 +/- 362 |

### Case B

| Penalty x | P5 diverts | P5 air | P2+ diverts | P2+ air | P2 mean | P2+ mean | P5 mean | P5 - P2 |
|---|---|---|---|---|---|---|---|---|
| x0.25 | K1,K4 | none | K2,K5 | drill 100 | 63,602 | 47,549 | 44,030 | -19,573 +/- 72 |
| x0.5 | K1,K4 | none | K2,K5 | drill 100, LED 200 | 69,733 | 61,677 | 54,312 | -15,420 +/- 139 |
| x1.0 | K3,K5 | drill 226 | K2,K5 | drill 100, LED 200 | 81,994 | 77,305 | 71,523 | -10,470 +/- 246 |
| x2.0 | K3,K5 | drill 320, LED 120 | K2,K5 | drill 100, LED 200 | 106,515 | 108,562 | 92,140 | -14,375 +/- 362 |

## 8. SAA convergence (P5, integer air; out-of-sample on base set)

### Case A

| S | solves | diversion sets | air drill | air LED | OOS mean range |
|---|---|---|---|---|---|
| 50 | 8 | K1,K3,K4 | 192-248 | 43-120 | 79,656 - 80,101 |
| 150 | 8 | K1,K3,K4 | 177-239 | 42-131 | 79,646 - 80,073 |
| 300 | 8 | K1,K3,K4 | 179-210 | 33-81 | 79,645 - 79,747 |

### Case B

| S | solves | diversion sets | air drill | air LED | OOS mean range |
|---|---|---|---|---|---|
| 50 | 8 | K1,K4; K3,K5 | 118-249 | 0-0 | 71,524 - 72,278 |
| 150 | 8 | K1,K4; K3,K5 | 114-221 | 0-0 | 71,525 - 72,089 |
| 300 | 8 | K1,K4; K3,K5 | 111-233 | 0-0 | 71,524 - 72,070 |

## 9. Domino extras (Case B)

- Exploratory (not pre-registered): one extra truck slot changes the P5r(0.3) in-sample objective by 5,376 AED (plan with 4 slots: K1,K2,K5 | drill 182).
- Domino stage 10 (independent refusal q=0.3): P5r(0.3) mean 85,500 vs P2 88,310; paired -2,809 +/- 416; p_better 0.773.

## 10. Timings (s)

| Block | seconds |
|---|---|
| A_stress | 0.2 |
| A_frontier | 72.1 |
| A_economics | 534.6 |
| A_sensitivity | 7.7 |
| A_convergence | 23.2 |
| B_stress | 0.3 |
| B_frontier | 86.7 |
| B_economics | 378.8 |
| B_sensitivity | 9.2 |
| B_convergence | 27.7 |

