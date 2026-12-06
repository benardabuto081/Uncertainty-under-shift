# Protocol Change Log

## 2026-11-18 (pre-freeze amendments to Document 2 wording)
- H1: "error-ranking quality adjusted for error rate and class balance" replaced by unadjusted error-detection AUROC difference (primary), with AUPRC reported alongside error prevalence.
  Reason: AUROC is prevalence-invariant (DR-008).
- H2: "risk reduction relative to random abstention" now defined as the fraction of oracle-achievable risk reduction captured at fixed coverage (normalises error-rate differences).
- Hypothesis directions and refutation logic unchanged. No data have been inspected.

## 2026-11-19 (Part 1 v0.2; no outer outcomes seen, no data inspected, no simulation run)
- Replaced the v0.1 outer-fold design (repeated held-in appearances) with single-assignment cross-fitting: each participant has exactly one held-in and one held-out-site prediction.
- Added fold-arm aggregation rules (rank and threshold within fold-arm; pool counts), conditional-on-fitted-ensembles estimand scope, inference candidate list with simulation-based selection, global all-or-nothing gate G1, outcome-blind freeze mechanics.
- Clarified G(c): reported with R(c) and R_all; the normalisation does not remove prevalence differences.
- Score set and primary score (DR-009) remain a recommendation. Fixed a bracket typo in the H3 sensitivity grid.

## 2026-11-19 (b) (synthetic simulation stage; no real data inspected)
- Added candidate interval procedures P1b and P2b to the simulation (whole-site resampling). Not a change to an approved procedure; the procedure set was a candidate list (Part 1 section 9).
- Opened an endpoint study for H2 (coverage levels and area-based capture) on synthetic data under the selection rule in DR-024. The approved H2 definition with c = 0.8 stands until a change is logged here with its rationale; no real-data outcome has been seen.
- Simulation run plan changed from the 72-scenario grid to a 12-scenario core design with an added extreme shift level (see simulation-specification.md amendments).

## Change log entry (synthetic stage; no real data inspected)
- H2 primary estimand changed from G(0.8) to area-based capture G_AURC (see DR-040). G(0.8) and G(0.5) are secondary. Reason: precision and sign detection in synthetic data. Hypothesis direction, Holm family and two-sided testing are unchanged.
- Interval procedure for primary inference set to P2 with P3 as sensitivity (DR-039).
- Gate level and delta to be set at the cohort-informed stage (DR-041).

## Change log entry (synthetic stage; no real data inspected)
- Gate lower-bound level changed from 95% to a provisional 90% (one-sided 10%), delta provisional 0.05, to be set at the cohort-informed stage (DR-045).
- Cohort audit thresholds R1 to R6 fixed before data and committed (DR-047).

## Change log entry (synthetic stage; no real data inspected)
- Gate lower-bound level changed from 95% to a provisional 90% (one-sided 10%), delta provisional 0.05, to be set at the cohort-informed stage (DR-045).
- Cohort audit thresholds R1 to R6 fixed before data and committed (DR-047).
