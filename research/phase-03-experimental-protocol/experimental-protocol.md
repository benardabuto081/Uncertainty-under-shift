# Experimental Research Protocol (Document 3) PART 1, v0.1 DRAFT

Date: 2026-11-18. Status: PROPOSED unless marked APPROVED. Not frozen. No data inspected. Numeric thresholds marked [SIM] are set only after the precision simulation (section 9).
Part 2 (model, training, preprocessing and shortcut audit, reproducibility, compute, governance, release) follows.

## 1. Design
Retrospective, observational machine-learning evaluation of PD vs healthy-control (HC) classification from baseline 3D T1-weighted MRI. For each trained ensemble, the same models are evaluated on
(a) held-in-site participants: participants from training sites who were excluded from training, and (b) held-out-site participants: all participants from sites withheld from development.
Dataset: PPMI, provisional (see dataset-feasibility-assessment.md). The study evaluates reliability; it does not propose a diagnostic tool or a new architecture. Causal shortcut claims are out of scope.

## 2. Notation and scores
Ensemble of M members; p_m = member probability of PD; pbar = mean of p_m; predicted class = 1 if pbar >= 0.5 (fixed threshold; sensitivity analysis with a validation-derived threshold); error e = 1 if predicted class differs from the label.
Uncertainty scores (higher = more uncertain):
- u_H: predictive entropy H(pbar) (PRIMARY). In binary classification it ranks identically to 1 - max(pbar, 1 - pbar).
- u_MI: mutual information = H(pbar) - mean_m H(p_m).
- u_A: expected member entropy mean_m H(p_m).
- u_MMC: 1 - mean_m max(p_m, 1 - p_m) (mean per-member confidence baseline).
Entropy base and tie handling are fixed in the analysis plan. M and architecture are not fixed here (DR-010).

## 3. Cohort definition (PROPOSED; counts unknown until access)
Unit: participant. One baseline 3D T1-weighted scan per participant. PD and HC defined by PPMI cohort assignment at the frozen data-cut date (date recorded; PPMI does not archive older versions).
Inclusion: enrolled PD or HC with a baseline 3D T1 scan passing acquisition criteria (3D, approximately 1 mm isotropic, documented sequence family) and quality control.
Exclusion: prodromal, genetic-cohort, non-manifesting carrier and other non-PD/HC categories; participants with missing site identifier; failed preprocessing or quality control; duplicate participants. Participants whose diagnostic label is changed or flagged in later data are handled by a rule fixed at audit and recorded.
Every exclusion is counted and its reason logged (cohort-audit output A2).
Primary analysis includes all field strengths and vendors meeting acquisition criteria; sensitivity analysis restricts to 3T. "Site" = PPMI clinical site identifier; sensitivity analysis uses site-by-scanner combination. Sites below a minimum size [SIM] stay in training/held-in roles only.

## 4. Partitioning (leakage controls)
Outer loop: grouped K-fold over sites (K fixed after audit, at least 5 if feasible, stratified so that no fold is dominated by one site and diagnosis mix is reasonable). In each outer fold:
1. Held-out sites S_out form the held-out test set.
2. Participants from the remaining sites are split at participant level, stratified by site and diagnosis, into training, validation (early stopping, any calibration, thresholds) and held-in test sets. Fractions [SIM].
3. Ensembles train on the training set only. All thresholds for H3 and any calibration are derived from validation data only.
4. Held-out test labels are never used for training, model selection, calibration, thresholds or the feasibility gate.
5. Preprocessing statistics (normalisation, any template) are computed from training data only; no harmonisation that uses held-out data.
Each participant is a held-out test participant in exactly one outer fold. Held-in test sets differ across folds; dependence between folds is handled in section 8.

## 5. Feasibility gate (PROPOSED, DR-011)
Purpose: establish that held-out-site classification carries enough signal to interpret uncertainty results.
Procedure: inner grouped cross-validation over the TRAINING sites of each outer fold (no outer held-out data used). Gate quantity: pooled inner held-out-site AUROC for classification with a site-clustered one-sided lower confidence bound.
Gate passes if the lower bound exceeds 0.5 + delta [SIM]. If the gate fails, the study reports a negative finding about task signal and does not test H1-H3; descriptive results are still reported.
The gate and its delta are frozen before any outer test prediction is generated. Published reference range for strict held-out-site discrimination (about AUC 0.67 in one preprint) informs the simulation grid, not the threshold itself.

## 6. Hypotheses and estimands (PROPOSED for freeze; directions pre-specified; analysis two-sided)
Error-detection analyses treat errors as the positive class.
H1. Estimand D1 = AUROC_err(u_H, held-in) - AUROC_err(u_H, held-out). Prediction: D1 > 0. AUROC is prevalence-invariant. AUPRC_err is reported with error prevalence and as AUPRC minus prevalence for each arm; error counts and classification accuracy are reported for each arm.
H2. For coverage c (fraction accepted, accepting the lowest-uncertainty cases by u_H): selective risk R(c) = error rate among accepted; R_all = error rate at c = 1; random-abstention baseline = R_all in expectation;
 oracle risk R_orc(c) = max(0, e - (1 - c)) / c, where e = overall error rate. Capture G(c) = (R_all - R(c)) / (R_all - R_orc(c)), the fraction of oracle-achievable risk reduction captured (0 = random abstention, 1 = oracle).
 Primary estimand D2 = G_in(c*) - G_out(c*) with c* = 0.8 [SIM]. Prediction D2 > 0. Secondary: G at c = 0.9, 0.7, 0.5; area-based capture G_AURC = (R_all - AURC) / (R_all - AURC_orc); absolute R(c) and risk-coverage curves with random and oracle baselines, descriptively (absolute risk differences largely reflect error-rate differences).
H3. Region C: confidence pbar_max >= tau_c AND mutual information <= tau_d. tau_c and tau_d are quantiles of the VALIDATION-set distributions (default: confidence in the top half, MI in the bottom half), with sensitivity grid {25%, 50%, 75%}; no held-out outcomes used.
 Estimand D3 = pi_out - pi_in, where pi = P(in C | error). Prediction D3 > 0. Co-reported: P(in C), P(error | C), and lift P(error | C) / P(error), because pi alone moves when region size moves.
H4 (exploratory). Paired difference in held-out AUROC_err between u_MI and u_H (and u_A, u_MMC); no multiplicity adjustment, labelled exploratory.
Interpretation rule for D1-D3: supported if the confidence interval excludes 0 in the predicted direction; refuted if it excludes 0 in the opposite direction or lies within a pre-specified equivalence margin [SIM]; otherwise inconclusive. All three outcomes are reportable results.

## 7. Endpoint hierarchy (PROPOSED; freeze before outcome analysis)
Primary family: D1, D2, D3, Holm-adjusted at two-sided alpha = 0.05. Gate precondition applies. Secondary: other coverages, G_AURC, AUPRC, other scores, site-specific results, calibration (Brier, ECE with reliability diagrams; calibration fit on validation data only), classification metrics (AUROC, sensitivity, specificity, F1 where appropriate).
Exploratory: H4, 3T-only and site-by-scanner sensitivity analyses, site-shift magnitude analyses.
Justification for H2 as the selective-prediction primary: raw AURC and R(c) differ between arms mainly because error rates differ; oracle-normalised capture isolates ranking quality for abstention.

## 8. Statistical analysis plan (PROPOSED)
Inference unit: site. Intervals use a two-stage cluster bootstrap: resample sites with replacement, then participants within sites, separately within each arm, B [SIM], percentile intervals, estimand recomputed on each replicate.
Dependence between arms and across folds (sites reappear as held-in in other folds) is to be assessed in simulation; sensitivity analysis: fold-level estimates combined by random-effects meta-analysis and leave-one-site-out resampling.
Training randomness: R independent ensemble replicates [SIM] with different seeds; the primary estimate averages over replicates, and the spread is reported. Site-shift magnitude (A8) is quantified on training-site data only.
Missing data: none imputed; exclusions counted. Class imbalance is reported and handled in training (Part 2). No test-set-driven tuning.

## 9. Precision and simulation requirements (MUST precede numeric thresholds)
Simulation, run by Bernard on the laptop (no imaging data needed), over: number of sites and site-size distribution from audit output A3; diagnosis ratio; classification AUROC grid (0.55 to 0.75); error-ranking AUROC grid (0.5 to 0.8) and true D1 values; intra-site correlation of errors and scores; number of outer folds K; held-in/validation fractions.
Outputs: CI half-width and coverage for D1-D3; operating characteristics for the gate (delta, one-sided bound) and for equivalence margins; minimum held-out error counts; choice of c*, K, B, R, minimum site size. Pseudocode will be provided before implementation. Numeric thresholds are frozen only after this analysis.

## 10. Freeze procedure
Freeze = a signed-off protocol version tagged in git before the first outer-fold test prediction is analysed. Later changes go to protocol-change-log.md with reasons, dates and whether any outer test results had been seen.

## 11. Preconditions (not met)
Verified DUA terms and eligibility; permission for cloud use if Colab is intended; cohort audit outputs A1-A8; simulation results. Until then: no data download, no cloud transfer, no model implementation.
