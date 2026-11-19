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
