# Research Gap Analysis (Document 2) v0.1 DRAFT

Date: 2026-11-18. Basis: literature-review-matrix.md v0.4, search-log.md (Passes 1-4).
Status key: ESTABLISHED (verified at least at abstract level) | WORKING ASSUMPTION | PROPOSED | OPEN.

## 1. Evidence base and its limits
Search was web-based, non-exhaustive, single-screener. Full text read: Wimmer et al. only. Several closest items are abstract-level.
Any "no study found" statement below is bounded by this.

## 2. Current state of research
### 2.1 Shortcuts and site information in medical and PD MRI (ESTABLISHED)
Shortcut learning is documented in medical imaging (DeGrave; Jabbour; Ong Ly; Yang; Tinauer). In PD T1 MRI, site information is
encoded in representations and in raw images (Souza 2023, 2024), and counterfactual removal of site reduced PD AUROC from 0.74 to
0.65 in one nine-site study (Vigneshwaran 2026, abstract-level). Presence of information is not proof of use; DeGrave et al. add that
external evaluation alone does not show reliance on pathology.
### 2.2 Cross-site PD classification is fragile (ESTABLISHED, abstract-level)
Unseen-site F1 0.36 (Vigneshwaran 2024); AUC 0.550 once batch-effect leakage was prevented (Saqib & Horovitz); AUC 0.670 for site-held-out
folds in early PD (bioRxiv preprint); very high external accuracies appear elsewhere (Franklin Open abstract: 94% external PPMI) without
verifiable leakage control.
### 2.3 Ensemble uncertainty and selective prediction under shift (ESTABLISHED for other tasks)
Deep ensembles are the most robust uncertainty method in a broad non-medical benchmark (Ovadia) and are widely used in medical imaging (Kurz).
Selective prediction has been evaluated under acquisition or dataset shift in chest X-ray, endoscopy and thyroid ultrasound; in the latter two,
MI or disagreement did not outperform simpler scores for error ranking or abstention (thyroid preprint; endoscopy).
### 2.4 Shortcuts and uncertainty (ESTABLISHED, synthetic only)
Wimmer et al. (workshop) show in synthetic MNIST variants that strong shortcuts make ensemble epistemic uncertainty appear as disagreement,
and note that members could share a shortcut without disagreement. Not tested.

## 3. What remains unresolved
1. Whether uncertainty scores rank errors as well for participants from unseen sites as for held-in participants of the same models, in PD T1 MRI.
2. How much error reduction abstention delivers under that shift, controlling for changed error rate and class balance.
3. How often errors under site shift are confident with low ensemble disagreement.
4. Whether MI offers any advantage over entropy or max softmax confidence in this setting.

## 4. Limitations of existing studies
- Shortcut/site studies in PD MRI measure representation content or accuracy, not uncertainty-based error ranking or abstention.
- Selective-prediction studies in neuroimaging found are slice-level, random-split or single-collection (brain tumour; Alzheimer's); one lists site-shift testing as an outstanding priority.
- Cross-site PD ensemble work (Franklin Open) is described as accuracy stabilisation; uncertainty not mentioned in the abstract.
- Many studies compare conditions with different error rates without adjusting; changes in error-ranking AUROC are then uninterpretable.
- Wimmer et al. is synthetic, small, and not an error-detection study.

## 5. Closest competing contributions
| Study | Establishes | Differs from our design | Is the difference significant? |
|---|---|---|---|
| Wimmer 2025 (workshop) | shortcuts drive disagreement (synthetic) | no medical data, no error ranking, unseen-class shift | Yes, but theoretical hook not competitor |
| Vigneshwaran 2026 | site used as shortcut in PD T1; AUROC drop 0.74 to 0.65 | probing/counterfactual, no uncertainty (abstract-level) | Yes if full text confirms |
| Franklin Open 2026 | stacked ensemble stabilises cross-site PD accuracy | accuracy not error ranking (abstract-level) | Pending full text |
| Multimodal AD/PD, MC Dropout (Sci Rep) | uncertainty with external PPMI validation | multimodal; evaluation of error ranking unknown | Pending full text |
| Thyroid (preprint) | MI worse than MSP/variance for error ranking under external shift | different organ/modality; preprint | Yes (task), informs H4 |
| Endoscopy 2026 | ensemble entropy abstention under resolution shift | different task; shift is resolution | Yes |
| Brain-tumour selective prediction 2026 | selective risk reduction; no external validation | no site shift | Yes |
| MS-AtroNet | evidential abstention on slices | slice-level; no site shift | Yes |
| Aperstein | rejection mechanisms in CXR | different task; cross-dataset status unchecked | Pending |
Differences that are NOT sufficient on their own: choosing PD instead of another disease; ensembles instead of another uncertainty method;
a larger or smaller sample.

## 6. The precise gap (PROPOSED)
No identified study evaluates, in PD vs HC T1 MRI classification, the same trained ensembles on held-in-site and held-out-site participants,
reporting error-ranking quality, selective-prediction risk and the share of confident low-disagreement errors with error-rate-aware outcomes
and site-clustered inference. The gap is a combination-and-design gap, not a new method.

## 7. Why it matters and why it may be feasible
Matters: an abstention policy is only useful if the score ranks errors; under shift both the score and the error rate change, and ensemble
members can share biases. Feasible (conditional, UNVERIFIED): requires enough sites with both diagnoses in the accessible cohort, adequate
held-out-site signal (feasibility gate; reference range AUC around 0.67), and compute for a small deep ensemble. PPMI cohort and site
distribution cannot be verified before access.

## 8. Title, question, objectives, hypotheses
Working title (PROPOSED, DR-005): Does ensemble uncertainty identify errors under site shift? A held-out-site evaluation in Parkinson's disease
T1 MRI classification.
Research question (APPROVED, DR-001): In PD vs HC T1-weighted MRI classification, how does the effectiveness of ensemble-based uncertainty measures for
identifying incorrect predictions and supporting selective prediction differ between held-in-site and held-out-site evaluation, and what proportion of
held-out-site errors remain confidently predicted with low ensemble disagreement?
General objective: quantify how error-ranking quality, selective risk and confident low-disagreement errors change between held-in and held-out sites for the same ensembles.
Specific objectives:
1. Establish, by a pre-specified gate, whether held-out-site classification carries enough signal to interpret uncertainty results.
2. Compare held-in and held-out error-ranking quality for predictive entropy, mutual information and max softmax confidence.
3. Characterise risk-coverage behaviour held-in versus held-out, with error-rate-aware outcomes.
4. Estimate the proportion of errors that are confident with low disagreement held-in versus held-out, thresholds set without held-out data.
5. Quantify the magnitude of site shift rather than assuming it.
Hypotheses (directional prediction, two-sided analysis, negative results reported; operational definitions in Phase 3):
- H1: error-ranking quality, adjusted for error rate and class balance, is lower for held-out-site participants than held-in participants. Refuted if the adjusted difference is zero or reversed within its site-clustered interval.
- H2: risk reduction from abstention at fixed coverage, relative to random abstention, is smaller held-out than held-in. Same refutation logic.
- H3: the proportion of errors that are confident with low disagreement is higher held-out than held-in.
- H4 (exploratory): MI does not rank errors better than predictive entropy or max softmax confidence.
Precondition: the feasibility gate (Phase 3). If it fails, results are reported as a negative finding about the task, and H1-H3 are not tested.

## 9. Expected contribution and scope
Contribution: empirical evidence (positive, null or negative) on the reliability of ensemble uncertainty under site shift in one clinically relevant neuroimaging task.
In scope: PD vs HC, T1 MRI, deep ensembles, held-in versus held-out sites, three uncertainty scores. Out of scope: new architectures, clinical claims,
causal shortcut claims, harmonisation methods, other diseases, foundation models.
Causality boundary: held-out-site degradation and encoded site information do not establish that site is used for individual predictions.

## 10. Novelty claims
PERMITTED (with search qualifiers, once confirmed in the manuscript): "In a documented but non-exhaustive search (Passes 1-4, 2026-11-18), no study was identified that
evaluates ensemble-based uncertainty for error ranking and selective prediction under held-out-site conditions in PD vs HC T1 MRI classification."
NOT PERMITTED: that shortcut learning, uncertainty under shortcuts, site shortcuts in PD MRI, ensembles for cross-site PD MRI, or selective prediction in medical imaging are new.

## 11. What would invalidate this gap
A full text showing held-out-site uncertainty/error-ranking evaluation in PD MRI (Franklin Open; multimodal AD/PD; Vigneshwaran 2026); cohort data too weak
or too few sites; a systematic search later finding a NEAR-IDENTICAL study.

## 12. Decisions pending
DR-005 (title); DR-006 (hypotheses); confirmation of scope boundaries above.

## Amendment 2026-11-18 (see protocol-change-log.md)
Section 8, H1 and H2 operational wording is superseded by Document 3 Part 1 (experimental-protocol.md). Title approved (DR-005). Hypothesis directions unchanged.
