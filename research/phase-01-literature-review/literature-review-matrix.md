# Literature Review Matrix (v0.1, DRAFT)

Date: 2026-11-18. Phase 1. Status: IN PROGRESS.

Verification levels: FT = full text read; ABS = abstract/landing page/record only; HANDOFF = taken from
the project handoff, NOT independently verified. Fields not yet extracted are marked "pending", never guessed.
Classification: F foundational | C closest competing | S supporting empirical | M methodological | D dataset/clinical.

## A. Closest competing or overlapping work

### A1. Wimmer, Bischl, Bothmann. Trust Me, I Know the Way: Predictive Uncertainty in the Presence of Shortcut Learning (C, FT)
- Venue/status: ICLR 2025 SCSL workshop paper; arXiv:2502.09137 (v2, Apr 2025). Not a full conference paper.
- Question: how shortcuts affect the epistemic component (mutual information) of ensemble uncertainty.
- Data/model: synthetic MNIST variants (3 pooled classes, colour or 1x1-patch shortcuts, 10k training images); small one-conv-layer CNN; deep ensembles of size 3 (size 5 in appendix); 3 runs.
- Uncertainty: entropy decomposition into total, aleatoric, epistemic (MI), normalised to [0,1].
- Metrics: distributions of uncertainty components among the 20% least-confident predictions; accuracy table.
- Finding: strong shortcuts produce near-maximal MI with high member confidence on unseen-class test data (members disagree confidently).
- Limits: synthetic; no medical data; OOD = unseen class; no error detection, no selective prediction; tiny ensembles/runs. The authors explicitly note shortcut learning may occur without conflict if all members converge on the same shortcut mapping; this is not tested.
- Relevance: motivates comparing MI with entropy/confidence and studying shared confident errors. Overlap with Q-v2: low-moderate (concept), none (setting, task, outcomes).

### A2. Vigneshwaran et al. Evaluating Shortcut Utilization ... through Counterfactual Analysis (C, ABS)
- Venue: MIDL 2026 (8th), PMLR 301:1653-1668, published 2026-05-18. An aggregator lists it as MIDL 2025; PMLR treated as authoritative; existence of an earlier version unresolved.
- Data: T1 MRI, 9 sites, 835 subjects (426 PD, 409 HC).
- Method: causal generative model producing counterfactuals that remove an attribute from penultimate-layer activations.
- Finding: removing site lowered PD AUROC from 0.74 to 0.65; removing sex changed it by 0.004. The paper states that probing tests show presence of attributes but not their use in the task.
- Uncertainty/selective prediction: none mentioned in the abstract. FULL TEXT NOT READ (PDF fetch blocked). Code: github.com/vibujithan/shortcut-analysis.
- Relevance: same task and domain; establishes that site is used as a shortcut in this setting and gives baseline expected AUROC. Overlap with Q-v2: moderate (domain/task), low (outcomes) pending full text.

### A3. Vigneshwaran et al. Improved multi-site PD classification using neuroimaging data with counterfactual inference (C/S, ABS)
- Venue: MIDL (PMLR 227:1304-1317, 2024; conference listed on the 2023 MIDL site).
- Data: features from 6 sites, 415 subjects (263 PD, 152 HC).
- Finding: on a previously unseen site, the counterfactual classifier reached weighted F1 0.68 versus 0.36 for observational training and 0.5 for a harmonisation baseline.
- Relevance: direct evidence that unseen-site PD classification can be near or below usable levels; informs the feasibility gate.

### A4. Souza et al. Identifying biases in a multicenter MRI database for PD classification (C/S, ABS)
- Venue: IEEE JBHI 28(4):2047-2054, 2024.
- Data: 1880 T1 scans, 41 centres (multi-study, not PPMI alone).
- Method: frozen PD classifier with a retrained linear layer predicting sex, scanner type, site.
- Finding: PD model accuracy 74%; the feature space predicts sex 75%, scanner 79%, site 71%.
- Limit: shows encoded information, not use (see A2).
- Relevance: justifies measuring site shift magnitude rather than assuming it.

### A5. Souza et al. Image-encoded biological and non-biological variables may be used as shortcuts ... multisite neuroimaging data (S, ABS)
- Venue: JAMIA 2023. Data: 1880 T1 scans, 41 sites, 12 studies.
- Finding: models classify originating site from T1; reported site-classification accuracy of 54% for at least one input type (details pending); disease status and scanner type were significant confounders; simple intensity harmonisation did not remove site information.

### A6. Saqib & Horovitz. Harmonization for PD multi-dataset T1 MRI morphometry classification (S, ABS)
- Data: 372 subjects (216 PD, 156 healthy) from 11 scanners; FreeSurfer and Jacobian features.
- Finding: pipelines with batch-effect leakage reached AUC 0.902; pipelines preventing leakage reached 0.550.
- Venue details to confirm (MDPI; volume 5 issue 4 article 42).
- Relevance: strongest warning that leakage control decides whether the task has signal.

### A7. Tafuri et al. Impact of harmonization on radiomic features in PD and healthy controls (D/S, ABS)
- Venue: Front Neurosci, 10 Oct 2022, doi 10.3389/fnins.2022.1012287. Data: PPMI T1, multiple sites, three vendors.
- Finding: site effects present in healthy-control radiomics, corrected by ComBat; harmonised AUC 0.77 versus 0.71 raw.
- Relevance: evidence that PPMI T1 data carry site effects.

## B. Selective prediction, error detection and uncertainty under shift

### B1. Aperstein et al. Multi-pathology Chest X-ray Classification with Rejection Mechanisms (S, ABS)
- arXiv:2509.10348 (Sep 2025); Research Square preprint exists. Scientific Reports publication in the handoff is UNVERIFIED; a repository shows a revised manuscript responding to reviewers.
- DenseNet-121 with entropy-based and confidence-interval-based rejection; quantile-based threshold calibration; PadChest, NIH ChestX-ray14, MIMIC-CXR.
- Finding: rejection improves accuracy/coverage trade-off; entropy-based rejection gave the highest average AUC.
- Relevance: selective CXR classification is not novel. Pending: whether evaluation is cross-dataset.

### B2. Thyroid nodule ultrasound: calibrated selective prediction with deep ensembles under dataset shift (S, ABS, PREPRINT)
- arXiv:2607.12075. Reported mean AURC: MI 0.045, predictive variance 0.036, max-softmax uncertainty 0.031 (lower is better); paired fold-aware bootstrap confirmed MI worse.
- Relevance: MI may rank errors worse than simple confidence; supports not privileging MI. Not peer-reviewed as far as checked.

### B3. Uncertainty-aware prediction across endoscopic domains (S, ABS)
- PMC13406633. ResNet-50 deep ensemble, entropy-guided abstention; laryngeal CE-NBI (210 patients) and HyperKvasir (6746 images); shift = acquisition resolution.
- Finding: accuracy rose from 0.683 at full coverage to 0.852 at 25% coverage under resolution shift.
- Relevance: selective prediction under a synthetic acquisition shift is established; site shift in real multi-site cohorts is a different test.

### B4. Uncertainty-aware selective prediction in brain-tumour MRI classification (S, ABS)
- Bioengineering 13(10):1184. BraTS2020; DenseNet121 glioma grading, 3D segmentation, report generation. Selective risk 2.24% versus baseline 3.40%; 35.3% of errors withheld.
- No site-held-out design. Relevance: the metric set (selective risk, error capture) is a useful model for reporting.

### B5. Lechuga Lopez, Shamout, Rudner. Empirical analysis of calibration and selective prediction in multimodal clinical condition classification (S, ABS)
- arXiv:2603.02719. Multimodal ICU (EHR + chest X-ray). Selective prediction degrades across many conditions; class-dependent miscalibration correlates with selective-AUC changes.

### B6. MS-AtroNet (S, ABS) and MUCRAN (S, ABS)
- MS-AtroNet (Springer, s44163-026-02337-2): Alzheimer slice classification with evidential uncertainty and abstention; slice-level, no site shift; states it does not establish patient-level diagnosis.
- MUCRAN (PMC9980829): clinical brain MRI, adversarial confound regression, ensemble uncertainty to exclude OOD scans in AD detection. OOD exclusion, not error ranking.

### B7. PD MRI ensemble with calibration (S, ABS)
- Springer, s42452-026-09389-0. Multi-architecture ensemble, temperature scaling; an analysis on a public set of 150 patients (831 slices). Dataset and validation details pending; no held-out-site uncertainty analysis seen.

## C. Shortcut learning in medical imaging

### C1. Ong Ly et al. (S, ABS) npj Digital Medicine 7:124, 14 May 2024. 13 datasets across X-ray, CT, ECG, clinical text and auscultation (handoff said imaging only; corrected). Performance overestimated by up to 20% on average due to data-acquisition-bias shortcuts; PEst estimator.
### C2. Yang et al. (S, ABS) Nature Medicine 30(10):2838-2848, 2024. Demographic shortcuts and fairness, six chest X-ray datasets plus dermatology and ophthalmology; correcting shortcuts reduced generalisation to new populations.
### C3. Tinauer et al. (S, ABS) Insights into Imaging 16:283, Dec 2025 (arXiv:2501.15831). ADNI, 990 matched T1 MRIs, 3D CNN, eight preprocessing configurations; accuracy stable across them; skull-stripping-induced contours used. Requires a preprocessing audit in our protocol.
### C4. Kina & Petersen. Prevalence calibration as shortcut mitigation (S, ABS) arXiv:2609.07922; chest drain/pneumothorax; CheXpert and SIIM-ACR. Venue unconfirmed.
### C5. Cajas et al. ShortKit-ML (M, ABS, PREPRINT) medRxiv 2026.04.29.26352053. Embedding-space shortcut auditing toolkit. Not a competitor.
### C6. DeGrave et al. (F, HANDOFF) Nature Machine Intelligence 2021. Pending verification.
### C7. Jabbour et al. (F, HANDOFF) PMLR 126, 2020. Pending verification.

## D. Uncertainty methodology
### D1. Ovadia et al. NeurIPS 2019 (F/M, HANDOFF) pending verification.
### D2. Kurz et al. JMIR Med Inform 2022 (M, HANDOFF) pending verification.
### D3. Lakshminarayanan et al. 2017 (deep ensembles) and Geifman & El-Yaniv 2017 (selective classification): cited in reviewed papers; to be added and verified.

## E. Dataset
### E1. PPMI governance (public documents, secondary reading): access via LONI IDA; publication policy requires acknowledgement with data-retrieval date and RRID:SCR_006431 and notification of the publications committee; the access-guidelines version current for MRI tier unresolved (v8.0 reported secondarily, v5.0 retrieved). DUA review pending.

## Critical synthesis (interim)
1. Shortcut and site effects in PD T1 MRI are well documented, but presence is not use (A2, A4).
2. Unseen-site PD classification is fragile (A3, A6), which makes a feasibility gate mandatory before reading uncertainty results.
3. Selective prediction and ensemble uncertainty under shift are established elsewhere (B1-B4), mostly with synthetic or acquisition-parameter shifts, other organs/tasks, or random splits; reporting quality varies.
4. MI is not reliably the best error ranker (B2), and Wimmer et al. argue disagreement appears under shortcuts but may be absent when members share the shortcut (A1).
5. No study found combining PD T1 MRI, held-out-site evaluation, ensemble error detection, risk-coverage and confident low-disagreement errors. SEARCH NOT SYSTEMATIC YET; no novelty claim permitted.

## Open verification list
DeGrave; Jabbour; Ovadia; Kurz; Aperstein status; full texts of A2-A6, B1-B3; systematic search protocol and log (databases, queries, dates).

## Addendum v0.2 (2026-11-18): verification updates

Entries below replace the HANDOFF-only entries C6, C7, D1, D2 (all now ABS-level: bibliographic details verified, full text not read).

### C6. DeGrave, Janizek, Lee. AI for radiographic COVID-19 detection selects shortcuts over signal (F, ABS)
- Nature Machine Intelligence, 31 May 2021, doi 10.1038/s42256-021-00338-7.
- Explainable-AI analysis of chest-radiograph COVID-19 models; models relied on confounders and failed in new hospitals.
- Key point for this project: external-data evaluation does not by itself show the model uses medically relevant pathology, since learned shortcuts may not impair performance at new sites.
- Implication: held-out-site results must not be used to claim absence or presence of shortcut use.

### C7. Jabbour, Fouhey, Kazerooni, Sjoding, Wiens. Deep Learning Applied to Chest X-Rays: Exploiting and Preventing Shortcuts (F, ABS)
- PMLR 126:750-782, MLHC 2020. Spurious class skew; attributes such as sex and age recoverable from chest X-rays; transfer learning proposed as mitigation.

### D1. Ovadia et al. Can You Trust Your Model's Uncertainty? Evaluating Predictive Uncertainty Under Dataset Shift (F/M, ABS via authors' blog; paper text not read)
- NeurIPS 2019. Images, text, online advertising and genomics. Uncertainty quality degrades under shift; models can become confidently wrong; deep ensembles most robust; small ensembles (e.g. 5) sufficient.
- Implication: supports M=5 as a defensible starting ensemble size, as a general non-medical finding only.

### D2. Kurz et al. Uncertainty Estimation in Medical Image Classification: Systematic Review (M, ABS)
- JMIR Med Inform 10(8):e36427, 2 Aug 2022. PRISMA review; 22 studies analysed in detail (2016-2021); MC Dropout and deep ensembles most frequent.
- Implication: ensemble uncertainty in medical imaging is not novel; the review predates 2022-2026 work.

### Status of handoff references
12 of 13 bibliographically verified. Aperstein (Scientific Reports publication) unverified. Full text read: Wimmer only.

### Remaining Phase 1 verification
Full texts of Vigneshwaran 2026, Souza 2024, Souza 2023, Saqib & Horovitz, and the selective-prediction papers B1-B3; logged systematic search; PPMI DUA text.

## Addendum v0.3 (2026-11-18): corrections and new entries after search Pass 2

### Correction to A5 (Souza et al., JAMIA 2023)
Abstract reports: DL models on T1-weighted and intensity-harmonised T1-weighted scans classified originating site with 85% accuracy; the log-Jacobian model reached 54%. Disease status and scanner type were significant confounders. Supersedes the earlier "54% for at least one input type" wording.

### New entries
- A8. Stabilizing MRI-based PD classification across clinical sites using ensemble deep learning (Franklin Open 17:100743, Dec 2026) (C?, ABS). T1/T2 MRI, stacked ensemble over base learners' probability outputs, external validation on PPMI without retraining. Uncertainty/error-ranking not described in the abstract. CLOSE-PENDING; full text required before any novelty statement.
- A9. Explainable 3D CNNs yield progression-linked saliency in early PD (bioRxiv 2025.11.17.688918v3, PREPRINT) (S, ABS). 249 T1w MRIs from 141 early PD subjects and 185 from 126 controls; five site-stratified folds evaluated only on unseen sites; ensemble accuracy 67.8%, AUC 0.670. Use: benchmark for expected held-out-site discrimination (feasibility gate, Phase 3).
- D4. Camacho et al. 2023 (NeuroImage: Clinical), explainable PD classification on a multi-centre T1 database (13 studies): holdout AUC 0.87, independent test set (S, ABS).
- D5. Mehta et al., Mov Disord 2026 supplement abstract: PPMI radiomics, 144 participants; accuracy across random seeds 0.46-0.87 (S, ABS, conference abstract). Use: instability of small-sample PD MRI results.

### Observations feeding later phases (not decisions)
1. Expected held-out-site AUROC for this task may be near 0.67; the feasibility gate (DR-002.1) must be calibrated to this realistic range and fixed in the protocol before data are examined.
2. Two independent external-shift studies (thyroid, endoscopy) report MI or ensemble disagreement not outperforming simpler confidence scores for error ranking or abstention; consistent with DR-002.4.
3. Reported performance for small PD MRI cohorts varies widely with the split (D5); supports site-level clustered inference and multiple seeds.

## Addendum v0.4 (2026-11-18): search Pass 4

### New entries
- M1. Leakage-resistant benchmark for multi-site brain connectivity graphs (ABIDE fMRI; PMC13703965) (M, ABS). Nested leave-one-site-out, 871 participants, 17 acquisition sites, locked external cohort; site correction identified as a route by which the held-out site can cross the split. Not our modality or task; template for held-out-site hygiene.
- M2. Lost in the Folds: When Cross-Validation Is Not a Deep Ensemble for Uncertainty Estimation (arXiv 2605.18329) (M, ABS, PREPRINT). Segmentation. CV-fold ensemble disagreement conflates epistemic uncertainty with data-exposure variability.

### Protocol requirements recorded (to carry into Phase 3, not yet decisions)
1. Ensemble members: independent deep ensemble (same training set, different seeds/initialisations), not CV-fold models (from M2).
2. Held-out sites may influence nothing, including model selection, thresholds and any site correction/harmonisation (from M1 and DR-002).
3. Wimmer et al. caution (shared shortcut -> no disagreement) is the stated motivation for analysing confident low-disagreement errors.

### Gap evidence (competitor's own stated limitation)
MS-AtroNet (Alzheimer slice classification with evidential uncertainty and abstention) lists scanner and site shift testing and subject-clustered statistical evaluation among outstanding priorities.
