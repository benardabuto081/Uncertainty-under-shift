# Protocol Change Log

## 2026-11-18 (pre-freeze amendments to Document 2 wording)
- H1: "error-ranking quality adjusted for error rate and class balance" replaced by unadjusted error-detection AUROC difference (primary), with AUPRC reported alongside error prevalence.
  Reason: AUROC is prevalence-invariant (DR-008).
- H2: "risk reduction relative to random abstention" now defined as the fraction of oracle-achievable risk reduction captured at fixed coverage (normalises error-rate differences).
- Hypothesis directions and refutation logic unchanged. No data have been inspected.
