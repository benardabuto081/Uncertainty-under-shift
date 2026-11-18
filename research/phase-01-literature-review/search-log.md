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
