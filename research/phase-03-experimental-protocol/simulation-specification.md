# Stage S-I Simulation Specification, v0.1

Date: 2026-11-19. Status: PROPOSED (specification of how Part 1 section 11 is executed). Governing documents: Part 1 v0.2 and Part 2 v0.2 (approved), which are not changed here.
Labels: [APPROVED] decided; [PROPOSED] not approved; [SIM] set by simulation results; [UNRESOLVED] open. All data are synthetic. Nothing here uses PPMI data.

## 1. Purpose and questions
S-I uses plausible scenarios and no cohort information. Questions:
Q1 Coverage and width of the candidate interval procedures for D1, D2, D3 under the real cross-fitting pipeline.
Q2 Type I error and power of the Holm family (two-sided alpha = 0.05, three primary tests) [APPROVED: Holm, alpha].
Q3 Operating characteristics of the feasibility gate G1.
Q4 How much retraining variability matters: conditional versus marginal coverage on a small scenario subset.
Q5 Precision requirements (sites, errors) that the cohort audit must report.
S-I results are provisional guidance. Final numeric parameters come from Stage S-II after the metadata-only cohort audit [APPROVED sequence, Part 2 section 18].

## 2. Generative model (synthetic)
Sites s = 1..S with sizes from a log-normal draw scaled to N_total (imbalance = size_sigma). Site prevalence logit(pi_s) = logit(pi_0) + prev_sigma * eta_s. Label y ~ Bernoulli(pi_s).
Features: q signal dimensions, (2y-1) * delta / 2 + c_s + noise, with site signal shift c_s ~ N(0, site_signal_sd^2) and delta set so that the ideal linear rule on the signal dimensions has AUROC target_auroc without site shift (delta = sqrt(2) * Phi^-1(target) / sqrt(q));
r fingerprint dimensions, b_s + noise, with site fingerprint b_s ~ N(0, fingerprint_sd^2). Mechanism: when prevalence varies by site and the fingerprint identifies the site, a learner can use the fingerprint as a shortcut. It helps for participants from sites seen in training and does not help at unseen sites.
Null scenario: prev_sigma = 0, fingerprint_sd = 0, site_signal_sd = 0 (no site structure); the true D values are then near zero, checked by the truth computation.
The generative model cannot set D1 directly (Part 1 section 11 lists true D1 values 0, 0.05, 0.10). Scenarios are chosen so that the Monte Carlo truth falls near those values, and the achieved truth is reported for every cell.

## 3. Scenario grid [PROPOSED, provisional]
S in {10, 20, 40}; N_total in {400, 800}; size_sigma in {0.5, 1.2}; target_auroc in {0.60, 0.70}; shortcut level (prev_sigma, fingerprint_sd) in {(0, 0) null, (0.5, 1.0) moderate, (1.0, 1.5) strong}; K = 5; n_site_min = 5; f_val = 0.2.
Simulation ensemble size M_sim = 5 (a simulation setting, not the study's M); separate sub-study over M_sim in {3, 5, 10} for mutual-information bias. d_signal = 4, d_fingerprint = 6. Replicates per cell: pilot 100, final at least 1000 [SIM], with Monte Carlo error reported.
The grid may be thinned (fractional design) after timing is measured. A reduction is logged, never silent.

## 4. Per-replicate pipeline (real Part 1 pipeline)
1 Draw site parameters and participants. 2 Build the design: site groups (seeded, size-balanced, diagnosis-aware greedy), single-assignment held-in folds a(i) with the n_site_min rule, development pool, stratified validation split. [Part 1 section 4]
3 For each outer fold train an ensemble of M_sim members on the training split (same split; members differ by seed: initialisation and minibatch order); early stopping on validation loss; predict validation, held-in test and held-out participants.
4 Scores u_H (primary), u_MI, u_A, u_MMC. [Part 1 section 2; DR-009 approved]
5 Aggregate by the Part 1 section 5 rules (rank and threshold within fold-arm, pool counts) to obtain D1, D2 (c* = 0.8, provisional), D3 (validation-quantile thresholds; default top half of confidence, bottom half of MI) and the secondary quantities.
6 Run the gate G1 (inner site-grouped CV inside each outer fold; global statistic; one-sided lower bound versus 0.5 + delta, with delta a scanned parameter).
7 Compute intervals and p-values by each candidate procedure. 8 Compute the truth (section 6). 9 Record coverage, width, rejection indicators, gate decision.

## 5. Ensemble learner
Small one-hidden-layer network in numpy (hidden units fixed, L2 penalty, logistic output, minibatch Adam), so that members started from different seeds disagree. A convex learner is not used because its members would coincide.

## 6. Truth (conditional on the fitted ensembles)
Held-out arm truth: for each fold, draw a large set of fresh sites from the same site distribution and evaluate that fold's ensemble on all their participants. Held-in arm truth: for each fold, draw many fresh participants at that fold's training sites (same site parameters), not used in training.
Apply the same section 5 estimator code to these large evaluation sets (fold-arm sizes of several thousand). Estimands D1, D2, D3 and the gate's target (true held-out classification AUROC) are taken from them.
Marginal truth (sub-study only): average the conditional truth over repeated datasets. Reference procedure P7 (full nested retraining bootstrap) is used only here.

## 7. Candidate inference procedures implemented in S-I
P1 Joint site-level weighted bootstrap conditional on the fitted ensembles: resample sites with replacement, then participants within resampled sites; each participant carries both predictions (held-in and held-out) and keeps its fold labels; recompute estimands; percentile interval; B [SIM], pilot 500.
P2 P1 with bootstrap-t (studentised) intervals. P3 Delete-one-site jackknife with t interval (df = S - 1). P6 Multiplier (Bayesian) bootstrap on site weights with participant weights within site.
Deferred: P4 (fold-level meta-analysis, sensitivity only), P5 (analytical placement-value variance, citation to verify before use), P7 (reference, sub-study).
Two-sided p-values for Holm: bootstrap p = 2 * min(P(T* <= 0), P(T* >= 0)) from the centred statistic; jackknife p from t. The p-value mechanics are fixed after S-I [UNRESOLVED].

## 8. Selection criteria for the interval procedure [PROPOSED; require approval BEFORE the full grid is run]
A procedure is acceptable for an estimand if, in every scenario with S >= 10 and K = 5, empirical coverage of nominal 95% intervals is at least 0.93 (Monte Carlo SE reported). The Holm family is acceptable if type I error in the null scenarios is at most 0.06.
Among acceptable procedures choose the one with the smallest median width. If none is acceptable for audit-like structures, report the limitation and reconsider the design with the investigator. Criteria are not changed after results are seen without a logged amendment.

## 9. Outputs (aggregate synthetic results; no restrictions on sharing)
T-A coverage and width by procedure, estimand, scenario. T-B Holm type I error (null) and power (shifted). T-C bias of the point estimators. T-D gate pass probability versus true held-out AUROC and delta; false pass and false stop rates. T-E conditional versus marginal coverage (sub-study).
T-F mutual-information bias versus M_sim. T-G minimum sites and held-out errors needed for a target interval width (feeds the cohort-audit requirements). Written to experiments/results/ as CSV with a configuration and seed record.

## 10. Reproducibility
Master seed to numpy SeedSequence spawn keys per scenario, replicate and stage; configuration file per run; commit hash and environment recorded; tests T1 to T9 must pass before any grid run.

## 11. Implementation order (one task at a time)
Task 20 data generator and design layer with leakage tests T1 to T5 and determinism. Task 21 ensemble learner, scores, aggregation metrics with hand-checked tests T6 and T7. Task 22 inference procedures. Task 23 gate and truth computation. Task 24 driver, timing, pilot run. Task 25 full grid after criteria approval.

## 12. Compute notes
WSL: 4 logical CPUs, about 3.8 GiB RAM. Use at most 3 worker processes. Outputs are small. Timing from the pilot decides the final grid [SIM].

## Implementation notes (2026-11-19)
- P2 is implemented as a bootstrap standard error with a t critical value on S - 1 degrees of freedom, not as a nested studentised bootstrap, because the nested version multiplies the cost by the inner replicate count. Reported as P2 in all outputs; its performance is part of the simulation results.
- P6 (multiplier bootstrap) is deferred to a later task because it requires weighted versions of every estimator. It remains planned for S-I.
- The oracle accepted-error count uses the discrete form max(0, E - (n - m)) with m = floor(c * n), identical to the Part 1 formula when c * n is an integer and consistent with the Part 1 rounding clause.
- Estimand code carries each participant's held-in and held-out predictions together in every resample, preserving the pairing required by Part 1 section 9.

## Amendment 2026-11-19: S-I run plan after timing and pilot (adopted under delegated authority; reversible before the freeze)
- Measured cost on the project laptop: about 5.6 s per replicate at B = 200 (scenario S = 20, N = 400): pipeline 1.45 s, gate 2.62 s, inference 1.46 s, truth 0.08 s. The 72-scenario grid at 100 replicates per cell was estimated at about 11 h on one worker and is not run.
- Pilot (3 scenarios, 5 replicates each, B = 200) is a smoke test and is not interpreted. Preliminary observations, not findings: D2 intervals are very wide (about 0.4 to 0.8) relative to true D2 (about 0.04 to 0.08); the strong level yields a true D1 of about 0.05.
- Core design replaces the grid for the main S-I run: 12 scenarios (4 shift levels x 3 scenarios, balanced over S in {10, 20, 40}), with an added "extreme" level (prev_sigma 1.5, fingerprint_sd 2.0, site_signal_sd 0.3) so that a true D1 near 0.10 can be reached. The 72-scenario grid builder is kept and unchanged.
- First pass: 100 replicates per scenario, B = 300, three workers with one thread each; extend to 200 replicates by resuming the same run with the same seed, B and configuration.
- Interval-selection criteria of section 8 are unchanged and apply to the scenarios actually run. Outputs T-A, T-B, T-D are produced by summarise.py; T-C, T-E, T-F, T-G follow in later passes. P6 and the M_sim sub-study remain planned.

## Amendment 2026-11-19 (b): procedures P1b and P2b, endpoint study, extension plan (adopted under delegated authority; reversible before the freeze)
- P1b and P2b are added to the S-I procedure set (whole-site resampling only; the participant-level second stage of P1 and P2 is omitted). Enabled by the extended flag; off by default so earlier output files keep their columns. They are judged by the section 8 criteria like the others; the same scenarios and seeds are used, so P1 to P3 results are reproduced exactly.
- The H2 endpoint study (separate output file) compares capture at coverage 0.5, 0.7, 0.8, 0.9 and an area-based capture, using the selection rule recorded as DR-024.
- Extension plan: after the 100-replicate pass, extend to 1000 replicates per scenario (same seed, B and configuration; resumable). Output T-C (bias), T-E (conditional versus marginal coverage), T-F (mutual-information bias versus simulation ensemble size) and T-G (precision requirements for site counts and held-out errors) follow in later passes. P6 (multiplier bootstrap) remains planned.
- Interpretation limit: all coverage statements are relative to the conditional truth of the fitted simulation ensembles and to the generative model, and are provisional until the cohort-informed Stage S-II.

## First-pass results note, 2026-11-19 (screening, not final)
- Core run, extended, 100 replicates per scenario x 12 scenarios, B = 300, simulation ensemble size 5, K = 5. Verdict report in experiments/results/core_ext_verdict.txt (not committed).
- Screening against coverage 0.93: P1b eliminated; P1, P2, P2b, P3 carried on. Null family-wise error (Holm, pooled): P1 0.003, P1b 0.053, P2 0.003, P2b 0.043, P3 0.057.
- Power observation: with N between 400 and 800 and 10 to 40 sites, Holm detected true D1 of about 0.06 in 12 to 14% of replicates and about 0.09 in about 21% (P2b, P3); the two-stage procedures detected 2 to 12%. Larger-N scenarios are needed to find the sample size at which the study can detect effects of this size.
- Endpoint study (100 replicates per scenario, 6 strong and extreme scenarios): area-based capture had the smallest relative width and the highest sign detection; see DR-030.
- Generator limitation: the true D3 is slightly negative in shifted scenarios because members disagree more at unfamiliar sites; the generator does not represent a shared deterministic shortcut, so H3 power cannot be assessed yet.
