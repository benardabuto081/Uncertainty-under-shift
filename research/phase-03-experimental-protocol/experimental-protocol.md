# Experimental Research Protocol (Document 3), PART 1, v0.2

Date: 2026-11-19. Status: APPROVED by Bernard on 2026-11-19 as the closed Part 1 text. NOT FROZEN: freezing follows the simulation and the cohort audit.
Supersedes v0.1 (committed in e04eb19; history preserved). No data have been inspected. No simulation has been run.

Status labels:
[APPROVED] decided by Bernard (date given; "v0.2 approval" = approved with this document on 2026-11-19)
[RECOMMENDED] proposed; NOT approved until Bernard says so
[UNRESOLVED] open question or dependency
[SIM] numeric value to be set by the simulation in section 11; not a decision

## 1. Design [APPROVED: question and title, 2026-11-19]
Retrospective, observational machine-learning evaluation of PD vs healthy-control (HC) classification from baseline 3D T1-weighted MRI, comparing held-in-site and held-out-site evaluation of the
same trained ensembles. Working title [APPROVED 2026-11-19]: Does Ensemble Uncertainty Identify Errors Under Site Shift? A Held-Out-Site Evaluation in Parkinson's Disease T1 MRI Classification.
Research question [APPROVED, DR-001]: unchanged. Positive, null and negative results are all acceptable [APPROVED]. Dataset: PPMI is provisional, NOT confirmed feasible [APPROVED instruction].
Out of scope: new architectures, diagnostic-tool claims, causal shortcut claims, harmonisation methods, other diseases.

## 2. Notation and scores
Ensemble of M members [M UNRESOLVED; DR-010]; p_m = member probability of PD; pbar = mean of p_m; predicted class = 1 if pbar >= 0.5 [RECOMMENDED; sensitivity analysis with a validation-derived threshold];
error e = 1 if predicted class differs from the label. Higher score = more uncertain.
Scores [RECOMMENDED; DR-009 awaits Bernard's explicit approval]:
- u_H predictive entropy H(pbar), proposed primary score.
- u_MI mutual information = H(pbar) - mean_m H(p_m).
- u_A expected member entropy.
- u_MMC mean per-member confidence baseline: 1 - mean_m max(p_m, 1 - p_m).
Mathematical note (accepted correction, DR-008): in binary classification H(pbar) is a strictly monotone function of max(pbar, 1 - pbar), so predictive entropy and maximum softmax confidence of the ensemble mean rank
participants identically (ties aside). They are not treated as separate comparators.

## 3. Cohort definition [RECOMMENDED; counts unknown until access]
Unit: participant. One baseline 3D T1-weighted scan per participant; PD and HC per PPMI cohort assignment at a frozen data-cut date (recorded). Inclusion: PD or HC with a baseline 3D T1 passing acquisition and quality criteria.
Exclusion: other PPMI categories (prodromal, genetic cohorts, non-manifesting carriers, others), missing site identifier, failed preprocessing or quality control, duplicates, with a rule for diagnostic-label changes fixed at audit. Every exclusion counted and logged.
Primary analysis includes all field strengths and vendors meeting acquisition criteria; sensitivity analyses: 3T only; site-by-scanner as the clustering unit. "Site" = PPMI clinical site identifier.
[UNRESOLVED] minimum site size and treatment of very small sites (kept as training-only is one option).

## 4. Evaluation structure [APPROVED 2026-11-19, v0.2 approval]: grouped K-fold with single-assignment cross-fitting
K and site grouping fixed after the cohort audit and simulation [SIM; UNRESOLVED].
Step 1 (site groups). Partition sites into K groups g(s) by a seeded, size-balanced, diagnosis-aware procedure; no group dominated by one site.
Step 2 (held-out-site role). In outer fold k, every participant whose site lies in group k is a held-out-site test participant. Each participant is held-out exactly once.
Step 3 (held-in role). Each participant i at site s receives exactly one held-in fold a(i) from the eligible set {k != g(s)} such that site s retains at least n_site_min [SIM] training participants in fold a(i).
 Assignment is seeded and stratified by diagnosis and site, and balanced so held-in test counts are similar across folds. If no fold is eligible, i has no held-in prediction; counts are reported and a paired-subset sensitivity analysis is run.
Step 4 (development pool). In fold k, participants who are neither held-out (group k) nor held-in test (a(i) = k) form the development pool D_k. D_k is split at participant level, stratified by site and diagnosis, into training and validation (validation fraction f_val [SIM]).
 Validation data are used only for early stopping, any calibration, and thresholds. Held-out and held-in test labels are never used for training, model selection, calibration, thresholds or the gate (section 10).
Step 5 (same ensemble, both arms). In fold k, one ensemble is trained on the training split and evaluates BOTH the held-in test participants {i: a(i) = k} and the held-out-site participants. [APPROVED principle, DR-002: same ensembles; held-in participants excluded from training.]
Properties: each participant has exactly one held-in prediction and exactly one held-out-site prediction (from different folds' ensembles); there are no repeated appearances within an arm; held-in and held-out arms contain the same participants and therefore the same site mix and diagnosis mix.
Preprocessing statistics are computed from training data only. No harmonisation or normalisation may use held-out data.
Cost: K ensembles of M members, plus the gate (section 10). Compute is assessed in Part 2 [UNRESOLVED].
Limitation: the contrast compares different ensembles for a given participant. It identifies the effect of "site seen versus site unseen during training" only to the extent that training sets of different folds are otherwise comparable; this is stated as a limitation, not assumed away.

## 5. Aggregation rules [APPROVED 2026-11-19, v0.2 approval]
Principle: rank and threshold WITHIN a fold-arm (one ensemble, one arm), then pool counts across folds. Scores from different ensembles are never ranked against each other.
Let fold-arm (k, arm) contain n_k,arm participants, of which E_k,arm are errors.
- AUROC_err (errors positive): pooled estimate = (sum over folds of concordant error/non-error pairs, ties as one half) / (sum over folds of number of error/non-error pairs), each counted within fold-arm. This is a pair-weighted average of fold-level AUROCs.
- AUPRC_err (secondary): fold-level AUPRC averaged with weights equal to the fold-arm error counts; reported with arm error prevalence and AUPRC minus prevalence. AUPRC is prevalence-sensitive; AUROC is not.
- Selective risk R(c): within each fold-arm, accept the fraction c with the lowest score; R(c) = pooled error rate among accepted participants across folds. R_all = pooled error rate.
- Oracle risk (within fold-arm): accepted errors under the oracle in fold-arm = n * max(0, e - (1 - c)), where e = E/n; R_orc(c) = sum over folds of these / (c * sum of n). Random-abstention baseline: R_all in expectation.
- H3 region C: thresholds tau_c, tau_d are fold-specific quantiles of the validation-set confidence and MI distributions (section 7); counts pooled across folds.
Rounding: with c*n not an integer, accept floor(c*n) participants and break ties by a seeded random order, fixed in advance.

## 6. Estimand scope and what the intervals mean [APPROVED 2026-11-19, v0.2 approval]
Primary inference is CONDITIONAL on the fitted ensembles: it quantifies uncertainty due to the sampling of participants and sites for those fitted models, and it does not quantify retraining variability.
Reason: no universal unbiased estimator of the variance of K-fold cross-validation exists (Bengio & Grandvalet, JMLR 2004), and overlapping training sets make evaluation errors across folds dependent through the models.
Retraining variability is addressed descriptively: R replicate ensembles (different seeds, and where feasible different seeded site groupings and held-in assignments) [R, UNRESOLVED], reporting the spread of estimates. No claim is made that intervals cover the performance of the training procedure.

## 7. Hypotheses and estimands [APPROVED: H1-H3 primary, H4 exploratory; operational wording APPROVED with v0.2, except the primary score, which awaits DR-009]
Errors are the positive class in error-detection analyses. Directions are pre-specified; tests are two-sided.
H1. D1 = AUROC_err(u_H, held-in) - AUROC_err(u_H, held-out). Prediction D1 > 0. AUROC_err is prevalence-invariant. AUPRC_err is reported with error prevalence for each arm. Error counts and classification accuracy are reported for each arm.
H2. G(c) = (R_all - R(c)) / (R_all - R_orc(c)), defined for c < 1 when R_all > R_orc(c). D2 = G_in(0.8) - G_out(0.8). Prediction D2 > 0. [G retained, APPROVED 2026-11-19; c = 0.8 provisional, APPROVED, subject to simulation.]
 Always reported per arm: G(c), absolute selective risk R(c), and overall error prevalence R_all, with intervals. Risk-coverage curves show the random-abstention and oracle baselines. Secondary coverages 0.9, 0.7, 0.5.
 What the normalisation does: it expresses risk reduction as a fraction of the reduction an oracle could attain in the same fold-arm, so the attainable amount, which depends on the arm's error rate, no longer scales the result directly.
 What it does not do: it does not remove prevalence differences between arms. (i) It compares fractions of different absolute quantities. (ii) Its denominator is small when the error rate is low or c is near 1, which makes G unstable. (iii) At a given coverage the attainable reduction depends on the error rate in a nonlinear way, e.g. at c = 0.8 an oracle attains zero risk if e <= 0.2, but only 0.1875 at e = 0.35 (illustrative arithmetic from the formula).
 (iv) G depends on ranking quality in the high-uncertainty tail, not on overall AUROC alone. Hence D2 is read as a difference in capture of attainable reduction, not as a prevalence-free quantity, and R_all differences are always reported next to it.
 Exploratory sensitivity analysis [UNRESOLVED whether to adopt]: compare observed D2 with the D2 implied by observed D1 and the two error rates under a binormal score model.
H3. Region C = {confidence pbar_max >= tau_c AND mutual information <= tau_d}. tau_c and tau_d are quantiles of the VALIDATION-set distributions in each fold, default top half of confidence and bottom half of MI, sensitivity grid {25%, 50%, 75%};
 no held-out or held-in test outcomes are used. D3 = pi_out - pi_in, pi = P(in C | error), pooled counts. Prediction D3 > 0. Co-reported: P(in C), P(error | C), lift P(error | C) / P(error).
H4 (exploratory, no multiplicity adjustment): paired held-out difference in AUROC_err between u_MI and u_H, and u_A, u_MMC.
Interpretation rule: supported if the multiplicity-adjusted interval excludes 0 in the predicted direction; refuted if it excludes 0 in the opposite direction or lies within an equivalence margin [SIM]; otherwise inconclusive. All outcomes are reportable.

## 8. Endpoint hierarchy and multiplicity
[APPROVED 2026-11-19] Holm adjustment across D1, D2, D3; two-sided alpha = 0.05.
[APPROVED with v0.2] Primary family: D1, D2, D3, conditional on the feasibility gate (section 10). Secondary: other coverages, AUPRC, other scores, site-specific results, calibration (Brier, ECE, reliability diagrams; calibration fitted on validation data only),
classification metrics (AUROC, sensitivity, specificity, F1 where appropriate). Exploratory: H4, 3T-only, site-by-scanner, paired-subset analyses, D2 decomposition.
How Holm p-values are obtained from the chosen interval procedure is fixed after simulation [UNRESOLVED].
[APPROVED] Endpoint hierarchy, estimands, thresholds, aggregation rules and inference procedure are frozen before outer-fold test outcomes are examined.

## 9. Statistical inference [framework APPROVED with v0.2; procedure UNRESOLVED]
Requirements (all must hold): respect (a) the pairing of each participant's held-in and held-out predictions, (b) clustering of participants within sites, (c) the fold structure, (d) the fact that no participant appears twice within an arm.
Candidate procedures (none validated yet):
P1 Joint site-level weighted bootstrap, conditional on fitted ensembles: resample sites with replacement, then participants within resampled sites; each resampled participant carries BOTH predictions (held-in and held-out) and keeps its fold labels; recompute estimands by the section 5 rules.
P2 P1 with studentised (bootstrap-t) intervals.
P3 Delete-one-site (and delete-one-site-group) jackknife with t-based intervals.
P4 Fold-level contrasts combined by random-effects meta-analysis (small K; sensitivity only).
P5 Analytical cluster-robust variance for AUROC using placement values [citation to be verified before use].
P6 Multiplier or Bayesian bootstrap on site weights (for few clusters).
P7 Full nested retraining bootstrap: infeasible for real data; used in simulation only as a reference for marginal coverage.
Selection criteria (pre-specified, section 11): empirical coverage of nominal 95% intervals and type I error of the Holm family, in simulated structures resembling the audit; choose the least conservative procedure that meets them. If none does for audit-like structures,
the limitation is reported and the design is reconsidered with Bernard. No procedure is chosen because it is convenient or because it gives narrower intervals.
Dependence assumptions made by conditional inference (to be checked in simulation): given the fitted ensembles, evaluation units from different sites are independent after accounting for within-site clustering.

## 10. Feasibility gate [G1 APPROVED 2026-11-19, v0.2 approval; numeric parameters [SIM]]
Purpose: establish that held-out-site classification carries enough signal to interpret uncertainty results. [APPROVED principle: pre-specified gate; DR-002.]
Design G1:
- Inner structure: within each outer fold k, the sites of D_k are partitioned into K_in site groups [SIM]; for each inner group, M_g models [UNRESOLVED; compute-dependent] are trained on the other inner groups and predict the held-out inner group. No outer test participant or label is used.
- Fold quantity: classification AUROC of inner held-out-site predictions, pair-weighted within inner folds (same rule as section 5).
- Combination: ONE global statistic = weighted mean of the K outer-fold inner AUROCs with fixed weights proportional to |D_k|. Inner estimates for different outer folds overlap, so the interval is computed by the procedure chosen in section 9 applied to the pooled inner predictions with sites as clusters.
- Bound with few sites: one-sided lower 95% bound L from the section 9 procedure; the delete-one-site jackknife and multiplier bootstrap are compared in simulation. If the number of evaluable sites falls below S_min [SIM], the gate is declared "not evaluable" and Bernard decides on a design change; it is never an automatic pass.
- Decision: pass iff L > 0.5 + delta [SIM]. The decision is GLOBAL and all-or-nothing: all K outer folds proceed or none. No outer fold is dropped, selected or re-weighted according to its inner result; per-fold inner AUROCs are reported descriptively with between-fold heterogeneity.
- Partial results: if some outer folds' inner AUROCs are low, nothing changes; heterogeneity is reported.
- Consequence of failure [APPROVED 2026-11-19]: D1-D3 are not tested; the study reports a negative finding about task signal. Outer-fold classification results are then computed and reported descriptively, labelled descriptive, with no inferential claims.
 There is no retry by retuning: the gate is run once per frozen model specification; any redesign is a logged protocol amendment, and the failed gate is reported in any resulting publication.
- Development discipline: architecture and hyperparameter development uses validation data and inner folds only; the number of configurations tried is logged.
Rejected alternative G2: one cheap pooled pilot on all participants using classification AUROC only; it uses outer test labels for a go/no-go decision and invites analytic flexibility.
Cost of G1 (K x K_in x M_g additional trainings) is a compute question for Part 2 [UNRESOLVED].

## 11. Simulation plan [APPROVED requirement: must reflect the actual evaluation structure]
Purpose: (a) assess validity of P1-P6 and the gate under the section 4 structure; (b) set every [SIM] value; (c) quantify attainable precision and feasibility before cohort inspection; (d) estimate the effect of training variability.
Data-generating model (cheap, runs on the laptop, no imaging data): S sites with sizes drawn from patterns resembling cohort audit output A3 (heavy-tailed, strongly imbalanced), site-specific diagnosis ratios, low-dimensional features with a class signal, a site random effect, and a site-correlated shortcut component of controllable strength;
learner: regularised logistic regression or small MLP trained in bootstrap or seeded ensembles so that members disagree; the REAL pipeline is run: site grouping, single-assignment cross-fitting, validation split, inner gate, section 5 aggregation.
Factors: number of sites and size imbalance; K; n_site_min; f_val; classifier AUROC (0.55-0.75); true D1 (0, 0.05, 0.10) and true error-ranking AUROC; intra-site correlation; shortcut strength; ensemble size (for MI bias); number of replicate ensembles.
Truth: (i) conditional truth for the specific fitted ensembles using very large independent samples from the held-in-site and new-site populations; (ii) marginal truth averaged over repeated datasets.
Outputs: coverage and width of each procedure for D1-D3 and for the gate bound; type I error and power of the Holm family under D = 0; bias of estimators; gate operating characteristics (pass probability versus true held-out AUROC; false pass and false stop rates);
minimum number of held-out errors and sites; choices of K, c*, S_min, delta, equivalence margins, f_val, n_site_min, B, R. At least 1000 replications per cell [SIM], with Monte Carlo error reported.
Pseudocode will be provided before implementation; Bernard writes and runs the code.

## 12. Freeze procedure and outcome-blindness [APPROVED: freeze before outer-fold outcomes; mechanics APPROVED with v0.2]
Freeze list: question, title, hypotheses and estimands, score set and primary score (once approved), cohort rules, fold construction and assignment algorithms and seeds, aggregation rules, inference procedure, gate parameters, c*, thresholds, equivalence margins, simulation outputs.
Mechanics: a git tag on the frozen protocol before any metric is computed on outer test predictions. Outer-fold predictions may be generated but are stored without computing endpoints until the tag exists. Amendments after freeze are logged in protocol-change-log.md with reasons, dates and whether any outer outcomes had been seen.

## 13. Decision status summary
APPROVED by Bernard: question and title; H1-H3 primary, H4 exploratory; G(c) retained, with G, R(c), R_all reported; c = 0.8 provisional; Holm across D1-D3, two-sided alpha = 0.05; freeze before outer outcomes; simulation reflects actual structure;
no assumed ensemble size or architecture; PPMI provisional; verify DUA before cloud transfers; three-way distinction; and, with v0.2 approval on 2026-11-19: cross-fitting structure, aggregation rules, conditional estimand and inference framework, gate G1, descriptive reporting after gate failure, freeze mechanics.
RECOMMENDED (not approved): score set and primary score u_H (DR-009); cohort definition details (section 3); predicted-class threshold 0.5.
UNRESOLVED: K and site grouping; n_site_min; f_val; S_min; delta; equivalence margins; K_in and M_g; R; B; ensemble size and architecture; chosen inference procedure and Holm p-value mechanics;
PPMI eligibility for an independent researcher; ethics determination; cloud permission; cohort counts; compute adequacy.

## Amendment (synthetic stage, before any real-data analysis; see DR-039 to DR-041)
- Section 7, H2: the primary estimand is D2 = G_AURC(held-in) - G_AURC(held-out), with G_AURC = (R_all - AURC) / (R_all - AURC_oracle). AURC is the mean selective risk over all coverage levels; for each fold-arm, participants are ordered by increasing uncertainty with seeded random tie-breaking, and the oracle orders correct predictions before errors; fold-arm values are pooled weighted by fold-arm size. G(0.8) and G(0.5) are secondary. Prediction D2 > 0 and the Holm family D1 to D3 are unchanged.
- Section 9: the interval procedure for primary inference is P2; P3 is a sensitivity analysis.
- Section 10: the one-sided level of the gate bound and delta are set from the cohort-informed simulation; the 95% level and delta = 0.05 are provisional.
