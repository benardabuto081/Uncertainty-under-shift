# Research Decisions Register

Status key: PROPOSED | APPROVED | VERIFIED | OPEN

## DR-001 Revised working research question (APPROVED, 2026-11-18)
In Parkinson's disease versus healthy-control T1-weighted MRI classification, how does the
effectiveness of ensemble-based uncertainty measures for identifying incorrect predictions and
supporting selective prediction differ between held-in-site and held-out-site evaluation, and what
proportion of held-out-site errors remain confidently predicted with low ensemble disagreement?
- Replaces the original provisional question (see initial audit below).
- Remains open to refinement if the full-text literature review gives a substantive reason.

## DR-002 Methodological principles (APPROVED, 2026-11-18)
1. Pre-specified feasibility gate on task signal before interpreting uncertainty performance.
2. Held-in and held-out sites evaluated with the SAME trained ensembles; held-in evaluation
   participants excluded from training.
3. Report classification performance and error prevalence alongside uncertainty metrics.
4. Compare predictive entropy, mutual information and max softmax confidence; MI not privileged.
5. Risk-coverage central; AURC proposed primary outcome; error-detection AUROC and AUPRC
   complementary. Endpoint hierarchy to be justified in the protocol before results are examined.
6. Shared confident errors = proportion of errors that are confident with low disagreement,
   compared held-in vs held-out.
7. Site-level clustering in statistical inference.
8. Quantify actual magnitude of site-related shift; do not assume PPMI provides strong shift.

## DR-003 Research gap (OPEN)
Not established. Interim view: combination appears unaddressed in sources found so far; systematic
neuroimaging selective-prediction search and remaining full-text checks outstanding.

## DR-004 Dataset (OPEN)
PPMI provisional. Cohort size, site count and site-by-diagnosis distribution unknown until access.
Owner is obtaining the Data Use Agreement. No participant data in chat, GitHub or unapproved tools.

## Initial audit findings (2026-11-18)
- Original primary outcome (delta in MI error-detection AUROC) confounded by differing error rate and
  class balance between conditions -> replaced by principles above.
- Original H3 near-tautological (shared errors have low MI by construction) -> reframed in DR-002.6.
- Task signal for PD vs HC on T1 MRI is weak across sites in the literature -> feasibility gate.
- Few sites weaken participant-level bootstrap inference -> site-level clustering.

## Bibliographic corrections
- Vigneshwaran et al. 2026: MIDL 2026 (8th), PMLR 301:1653-1668, published 2026-05-18.
  https://proceedings.mlr.press/v301/vigneshwaran26a.html (an aggregator lists it as MIDL 2025; unresolved).
- Wimmer, Bischl, Bothmann: ICLR 2025 SCSL workshop paper, arXiv:2502.09137. Synthetic MNIST only.
- Souza et al. 2024: IEEE JBHI 28(4):2047-2054; 1880 scans, 41 centres (multi-study, not PPMI alone).
- Aperstein et al.: arXiv:2509.10348 titled "Multi-pathology Chest X-ray Classification with Rejection
  Mechanisms"; Scientific Reports status and title UNVERIFIED.
- Kina & Petersen: arXiv:2609.07922; venue unverified.

## DR-003 UPDATE: Phase 1 closed (APPROVED by Bernard, 2026-11-18)
Phase 1 search closed after Passes 1-4 with the hedged claim wording in search-log.md. Limitations carried forward:
non-exhaustive web-based search, single screener, abstract-level reading of several CLOSE-PENDING items
(Franklin Open 17:100743; multimodal AD/PD Sci Rep study; Vigneshwaran 2026; Aperstein publication status).
Reopen only if full-text reading shows a NEAR-IDENTICAL competitor.

## DR-005 Working title (PROPOSED, 2026-11-18)
Replace "When Uncertainty Fails in Medical Imaging" (presupposes the result) with a neutral title, e.g.
"Does ensemble uncertainty identify errors under site shift? A held-out-site evaluation in Parkinson's disease T1 MRI classification".
Status: awaiting Bernard's decision.

## DR-006 Hypotheses H1-H3 operationalised (PROPOSED, 2026-11-18)
See research/phase-02-research-gap/research-gap-analysis.md section 8. Endpoint hierarchy to be fixed in Phase 3 before data inspection.

## DR-007 PPMI feasibility (OPEN, 2026-11-18)
Public secondary sources describe a multi-site baseline T1 protocol; feasibility for held-out-site evaluation is NOT established. Go/no-go at the cohort audit using the outputs in
research/phase-03-experimental-protocol/dataset-feasibility-assessment.md. Dependencies on Bernard: DUA text, independent-researcher eligibility, ethics determination, hardware details.

## DR-005 UPDATE: Working title APPROVED (Bernard, 2026-11-18)
Does Ensemble Uncertainty Identify Errors Under Site Shift? A Held-Out-Site Evaluation in Parkinson's Disease T1 MRI Classification.

## DR-006 UPDATE: Hypotheses APPROVED WITH REFINEMENT (Bernard, 2026-11-18)
H1-H3 primary, H4 exploratory. Refinements: H1 separates error-detection AUROC (prevalence-invariant) from prevalence-sensitive AUPRC, which is always reported with
error prevalence; risk-coverage includes an explicit random-abstention baseline; H2 specifies the exact risk-reduction calculation; H3 defines confidence and low disagreement
with thresholds set without held-out-site outcomes; all inference is site-cluster aware. Two-sided analysis, pre-specified directional predictions and explicit refutation
criteria retained. Endpoint hierarchy and operational definitions frozen in the protocol before outcome analysis. Positive, null and negative results are all acceptable.

## DR-008 Correction of earlier statement on AUROC (ACCEPTED, 2026-11-18)
The initial audit said error-detection AUROC is confounded by error prevalence. That was inaccurate: AUROC is rank-based and prevalence-invariant. Error-rate dependence applies to
AUPRC, raw selective risk and AURC. Document 2 H1/H2 wording is superseded (see protocol-change-log.md).

## DR-009 Score set and primary score (PROPOSED)
In binary classification predictive entropy of the ensemble mean and max softmax confidence of the ensemble mean give identical rankings. Compared scores: total uncertainty
(predictive entropy), mutual information, expected member entropy, mean per-member confidence. Primary score for H1: predictive entropy.

## DR-010 Ensemble size and architecture not assumed (APPROVED instruction, 2026-11-18)
Five members and a particular 3D CNN are not fixed. Ensemble size and architecture are decided from the audited data and measured compute, and documented in Part 2.

## DR-011 Feasibility gate design (PROPOSED)
Gate evaluated by an inner leave-site-out cross-validation within training sites; outer held-out sites untouched until the gate passes. Numeric thresholds only after precision simulation.

## DR-012 Governance stop condition (PROPOSED)
No restricted data on Google Colab, Google Drive or any third-party service until the PPMI DUA and any access conditions have been read and cloud use is confirmed permitted.
Independent-researcher eligibility is NOT established; public FAQ language is ambiguous. If an institutional sponsor is required, compliant options will be presented before any change to arrangements.
