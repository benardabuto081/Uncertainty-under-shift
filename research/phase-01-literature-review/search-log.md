# Search Log (Phase 1)

Protocol: search-protocol.md v1.0. This log is append-only; each pass is dated.

## Method limits (apply to every pass)
- Searches were run through a general AI-assisted web search tool, NOT through native PubMed/IEEE/Scopus interfaces.
  Exact hit counts are therefore unavailable and are logged as "n/a".
- Single screener; abstract/snippet screening only unless stated; full texts read only where marked FT.
- Several full-text pages (PMC, Nature) were not retrievable by the tool (bot checks / client errors).

## Pre-protocol exploratory searches (2026-11-18, before protocol v1.0)
Ad hoc queries during the initial audit on: selective prediction under site shift in medical imaging; PD MRI
uncertainty and ensembles; neuroimaging selective prediction; reference verification. Their findings are in the matrix
(entries B1-B7). They are disclosed here because they preceded the protocol and were not run to a fixed string.

## Pass 1 (2026-11-18)
| Source | Query set | Query (as run) | Hits | Notes |
|---|---|---|---|---|
| Web (extended) | Q1 | brain MRI deep ensemble uncertainty selective prediction external site validation misclassification detection neuroimaging classification | n/a (top 10) | No DIRECT. CLOSE: brain-tumour MRI selective prediction (no external validation). Others context (tumour ensembles, meningioma segmentation). |
| Web (extended) | Q3 | Parkinson's disease MRI classification uncertainty quantification Monte Carlo dropout ensemble external site validation PPMI | n/a (top 10) | CLOSE-PENDING: multimodal AD/PD MRI+EEG+SNP with MC Dropout and external PPMI/ADNI validation (Sci Rep, PMC12820246); full text not retrievable. Non-imaging PD UQ studies = context. |
| Web (extended) | Q5 | shortcut learning uncertainty ensemble disagreement medical imaging confident errors site shift failure detection | n/a (top 10) | No DIRECT. Context: ensemble variability as confounding signal (MDPI MAKE 8(6):146); segmentation failure-detection benchmark noting ensembles can agree on wrong output (arXiv 2406.03323); BraTS-GoAT reliability under synthetic shift (arXiv 2608.13223); "Lost in the Folds" (arXiv 2605.18329). |

### Candidate classification after Pass 1
| Item | Class | Reason |
|---|---|---|
| Brain-tumour MRI selective prediction (Bioengineering 13(10):1184) | CLOSE | criteria 1 and 3; states no external validation |
| MS-AtroNet Alzheimer slice classification (Springer s44163-026-02337-2) | CLOSE | criteria 1 and 3 (abstention); slice-level, no site shift |
| Thyroid ultrasound deep-ensemble selective prediction under dataset shift (arXiv 2607.12075) | CLOSE | criteria 2 and 3, not neuroimaging; preprint |
| Endoscopy deep-ensemble selective prediction (PMC13406633) | CLOSE | criteria 2 (resolution shift) and 3, not neuroimaging |
| Aperstein et al. (arXiv 2509.10348) | CLOSE-PENDING | selective rejection in CXR; cross-dataset design to be checked |
| Multimodal AD/PD classification with MC Dropout (Sci Rep) | CLOSE-PENDING | PPMI external validation + uncertainty; error-ranking/selective evaluation unknown |
| Vigneshwaran 2026 | CONTEXT (pending FT) | same task/domain; no uncertainty in abstract |
| BraTS-GoAT reliability (arXiv 2608.13223) | CONTEXT | segmentation; synthetic shift |
| Segmentation failure-detection benchmark (arXiv 2406.03323) | CONTEXT | segmentation; relevant precedent for shared confident errors |
| Ensemble variability as confounding signal (MDPI MAKE 8(6):146) | CONTEXT | ensemble-level confounding detection, not error ranking |

### Pass 1 conclusion
No DIRECT and no NEAR-IDENTICAL competitor found in Pass 1. Stopping rule NOT met.

## Remaining passes required by protocol
- Run Q2 (medical imaging, any organ) and Q4 (PD site/shortcut) on all sources.
- Snowball from the five seed papers (reference lists and forward citations).
- Read full texts of CLOSE-PENDING items and Vigneshwaran 2026.
- Run two further query variants after the last new finding; stop if no new DIRECT/CLOSE items.
- Bernard (optional): run Q1 and Q3 in PubMed and report counts and titles.

## Claim status
"No direct competitor found" may NOT yet be written in any document. Permitted wording for now:
"No direct competitor was identified in an initial exploratory search (Pass 1, 2026-11-18); systematic search ongoing."

## Pass 2 (2026-11-18)
| Source | Query set | Query (as run) | Hits | Notes |
|---|---|---|---|---|
| Web (extended) | Q4 | Parkinson's disease T1 MRI deep learning site effects shortcut held-out site generalization 2026 | n/a (top 10) | New CLOSE-PENDING: Franklin Open vol 17, art 100743 (Dec 2026), stacked ensemble for cross-site PD MRI with external PPMI validation. Benchmark: bioRxiv 2025.11.17.688918v3, 3D CNNs on site-stratified folds, unseen-site ensemble accuracy 67.8%, AUC 0.670. Context: Mehta et al. MDS 2026 abstract (PPMI radiomics, accuracy 0.46-0.87 across seeds); Camacho et al. 2023 NeuroImage Clinical (13 studies, holdout AUC 0.87). Souza 2023 JAMIA abstract gives 85% site accuracy for T1 and harmonised T1. |
| Web (extended) | Q2 | selective classification risk-coverage external hospital multi-site medical imaging uncertainty fails under distribution shift confident errors ensemble | n/a (top 10) | No DIRECT. Thyroid (arXiv 2607.12075): external dataset shift (TN3K), five-member ensemble, MSP and variance rank errors better than MI. Endoscopy (Biomedicines 14(7):1616): recalibration restores calibration not discrimination; selective prediction mitigates residual confident-wrong predictions. Brain-tumour selective prediction: captured 65.5% of oracle-achievable risk reduction. |

### Candidate classification updates after Pass 2
| Item | Class | Reason |
|---|---|---|
| Stabilizing MRI-based PD classification across clinical sites using ensemble deep learning (Franklin Open 17:100743) | CLOSE-PENDING | criteria 1 and 2 (PD MRI, cross-site, ensemble); uncertainty/error-ranking evaluation unknown; full text NOT read |
| Explainable 3D CNNs, site-stratified folds (bioRxiv 2025.11.17.688918v3) | CONTEXT | held-out-site PD T1 classification; no uncertainty; preprint; benchmark for expected AUROC |
| Camacho et al. 2023 NeuroImage Clinical | CONTEXT | multi-study PD T1 model with independent test set; no uncertainty evaluation seen |

### Pass 2 conclusion
No DIRECT and no NEAR-IDENTICAL competitor found. Stopping rule NOT met. Still outstanding: snowballing from the five seed papers; full texts of CLOSE-PENDING items (Franklin Open study, multimodal AD/PD Sci Rep study, Aperstein) and Vigneshwaran 2026; two further query variants after the last new finding.

## Pass 3 (2026-11-18)
| Source | Query set | Query (as run) | Hits | Notes |
|---|---|---|---|---|
| Web (extended) | targeted | "Stabilizing MRI-based Parkinson's disease classification across clinical sites using ensemble deep learning" | n/a | Abstract only (ScienceDirect blocked full text). Stacked ensemble vs individual models vs simple averaging ensemble; accuracy 96% primary dataset, 94% on external PPMI; no uncertainty/error-ranking/selective prediction mentioned in abstract. Remains CLOSE-PENDING. Caution: headline external accuracy is far above the 0.67 AUC reported for strictly site-held-out folds in a separate preprint (bioRxiv 2025.11.17.688918v3); cohort composition and leakage control unknown. |
| Web (extended) | lead | same search, result 239 | n/a | arXiv 2407.17380: multi-cohort PD MRI study using PPMI, NEUROCON and Tao Wu open datasets. Lead for Phase 3 dataset feasibility (possible leave-study-out); access terms and sizes NOT verified. |

### Full-text access status (end of Pass 3)
Not retrievable by the tool: Franklin Open study (ScienceDirect), multimodal AD/PD Sci Rep study (PMC/Nature), Vigneshwaran 2026 PDF, Aperstein publication page.
Action available to Bernard (optional): upload the PDFs. Otherwise all claims about these papers remain abstract-level and flagged.

### Proposed bounded close for Phase 1 literature search (for Bernard's approval)
1. One further pass: snowballing from seed papers (reference lists in retrievable arXiv/PMLR versions; forward citations via web search) and two query variants.
2. If no DIRECT/NEAR-IDENTICAL item appears, close the search with the hedged claim wording below and move to the Research Gap Analysis.
3. Full-text confirmation of the CLOSE-PENDING items remains a listed limitation unless PDFs are supplied.
Hedged claim wording: "In a documented but non-exhaustive search (Passes 1-4, 2026-11-18, web-based, single screener), no study was identified that evaluates ensemble-based uncertainty for error ranking and selective prediction under held-out-site conditions in PD vs HC T1 MRI classification; several studies address neighbouring questions (see Matrix)."

## Pass 4 (2026-11-18)
| Source | Query set | Query (as run) | Hits | Notes |
|---|---|---|---|---|
| Web (extended) | snowball | "Trust Me, I Know the Way" Wimmer shortcut uncertainty cited medical imaging ensemble epistemic disagreement shortcut 2026 | n/a | No medical-imaging forward citation found. Confirms workshop status (ICLR 2025 SCSL). Third-party summary repeats caveat that all members may share one shortcut (zero disagreement). "Lost in the Folds" (arXiv 2605.18329): CV-fold ensembles conflate epistemic uncertainty with data-exposure variability (segmentation). |
| Web (extended) | variant 1 | uncertainty unseen scanner site MRI classification abstain referral rejects errors multi-site brain disease classification calibration leave-site-out | n/a | No DIRECT. Methodological: nested leave-one-site-out leakage-resistant benchmark (ABIDE fMRI, 871 participants, 17 sites; PMC13703965). MS-AtroNet lists scanner/site shift testing as an outstanding priority. |

### Pass 4 conclusion
No DIRECT and no NEAR-IDENTICAL competitor found after four passes. Stopping rule: snowballing from seed papers is only partly complete (reference lists of PMLR/arXiv versions not exhaustively mined; forward citations unavailable through the tool); full texts of CLOSE-PENDING items not read. Search is documented but NOT exhaustive. Closing statement requires Bernard's approval (see PROJECT_STATUS.md).
