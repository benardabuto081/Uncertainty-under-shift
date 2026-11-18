# Systematic Search Protocol (Phase 1)

Version 1.0, 2026-11-18. Written BEFORE the systematic search is run. Changes are logged at the end.

## Purpose
Establish whether prior work already evaluates ensemble uncertainty for error detection and selective prediction
under site shift in neuroimaging classification, and specifically in PD vs HC T1 MRI. This protocol governs any
novelty claim.

## Direct-competitor definition (fixed in advance)
A study is a DIRECT COMPETITOR if it meets ALL of:
1. Classification task on structural brain MRI (any disease), with a deep model or ensemble.
2. Evaluation on held-out or external acquisition sites/scanners/studies (not only random splits).
3. Evaluates uncertainty scores for ranking errors (error-detection AUROC/AUPRC) or selective prediction
   (risk-coverage, selective risk, abstention).
A study meeting 1-3 in PD vs HC is a NEAR-IDENTICAL competitor and triggers a Q-v2 review.
A study meeting 2-3 outside neuroimaging, or 1 and 3 without site shift, is a CLOSE competitor.
Anything else relevant is CONTEXT.

## Sources
PubMed; arXiv (cs.CV, cs.LG, eess.IV); medRxiv; Google Scholar; IEEE Xplore; PMLR proceedings (MIDL, MLHC);
MICCAI proceedings and workshops; the reference lists and forward citations of: Wimmer 2025, Vigneshwaran 2026,
Souza 2024, Aperstein, Kurz 2022.
Date window: 2017-01-01 to 2026-11-18 (deep ensembles introduced 2017). Language: English.

## Concept blocks
- S (shift): multi-site OR multisite OR multicenter OR multicentre OR "site effect*" OR "scanner effect*" OR
  "domain shift" OR "distribution shift" OR "dataset shift" OR "external validation" OR "unseen site*" OR
  "leave-one-site-out"
- U (uncertainty): uncertainty OR "deep ensemble*" OR ensemble* OR "mutual information" OR "predictive entropy" OR
  calibration OR epistemic
- E (error/selective): "selective prediction" OR "selective classification" OR "risk-coverage" OR "reject option" OR
  abstention OR "failure detection" OR "misclassification detection" OR "error detection" OR deferral
- N (neuroimaging): Parkinson* OR neuroimaging OR "brain MRI" OR "structural MRI" OR "T1-weighted"
- M (model): "deep learning" OR "neural network*" OR "machine learning"

## Query sets
- Q1 (core): S AND U AND E AND N AND M
- Q2 (medical imaging, any organ): S AND U AND E AND ("medical imaging" OR radiolog* OR MRI) AND M
- Q3 (PD uncertainty): Parkinson* AND (MRI OR "T1-weighted") AND U AND M
- Q4 (PD site/shortcut): Parkinson* AND (MRI OR "T1-weighted") AND (site OR scanner OR shortcut OR harmoni*)
- Q5 (uncertainty vs shortcut): shortcut AND (uncertainty OR ensemble OR "mutual information") AND ("medical imaging" OR MRI)
Syntax is adapted per database (field tags); the adapted string and the date run are recorded in the log.

## Screening
Stage 1: title/abstract against the definition above. Stage 2: full text for every candidate DIRECT or CLOSE item.
Record reason for each exclusion at Stage 2. Single screener (AI-assisted web search) with investigator spot-checking a sample of
excluded items; this limitation is stated in any manuscript.

## Log format (search-log.md)
Date | Source | Query set | Exact string | Hits | Screened | Candidates | Notes
Each candidate gets: citation, status (preprint/peer-reviewed), classification (DIRECT/CLOSE/CONTEXT), reason.

## Stopping rule
Stop when Q1-Q5 are run on all sources, snowballing from the five seed papers is complete, and the last
two additional query variants return no new DIRECT or CLOSE items.

## Claim rules
- "No direct competitor found" may be written ONLY with the date, sources and query sets listed.
- Absence of evidence in this search is not proof; the manuscript must say so.
- Any NEAR-IDENTICAL competitor found triggers a stop and a decision from Bernard.

## Change log
- 2026-11-18: v1.0 created.
