# Phase 1 Summary (DRAFT)

Date: 2026-11-18. Status: Phase 1 closed with stated limitations.

## What was investigated and why
Existing evidence on (a) shortcut and site effects in medical and PD MRI, (b) ensemble uncertainty and selective
prediction under dataset shift, (c) PD T1 MRI classification across sites, to establish whether the question in
DR-001 is already answered and what a defensible study would require.

## Sources and methods
13 handoff references verified (12 bibliographically; Aperstein publication unverified), plus about 20 further sources.
Protocol-governed search (search-protocol.md v1.0), four logged passes (search-log.md), matrix v0.4. Web-based search,
single screener. Full text read: Wimmer et al. only; others at abstract/record level.

## Findings (evidence)
- Site information is encoded in PD T1 representations and in raw T1 (site classification 85% in one study); presence
  is not shown to equal use (Souza 2023/2024; Vigneshwaran 2026).
- Unseen-site PD classification is fragile: AUC 0.670 for site-held-out folds in one preprint; very high external accuracies
  reported elsewhere without clear leakage control.
- Ensemble uncertainty and selective prediction are established in other tasks; in two external-shift studies MI/disagreement
  ranked errors no better than simpler scores (thyroid preprint; endoscopy).
- Wimmer et al. (workshop, synthetic) link shortcuts to disagreement and note members could share a shortcut without disagreement.
- No study found combining PD T1 MRI, held-out-site evaluation, ensemble error ranking, risk-coverage and confident low-disagreement errors.

## Interpretation (not evidence)
A narrow combination-type gap probably exists; it is not yet proven.

## Decisions
DR-001 to DR-003 (see register). Protocol requirements noted: independent deep ensemble; strict held-out-site hygiene; preprocessing audit.

## Limitations
Non-exhaustive search; abstract-level reading; Aperstein, Franklin Open and multimodal AD/PD study unresolved.

## Unresolved
Full texts; PPMI feasibility and DUA; alternative cohorts (NEUROCON, Tao Wu) unverified.

## Implications for Phase 2
Define the gap as a combination of design and outcomes; pre-register hypotheses that can fail; make the feasibility gate a precondition.
