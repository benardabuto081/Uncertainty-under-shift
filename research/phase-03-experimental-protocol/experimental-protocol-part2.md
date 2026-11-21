# Experimental Research Protocol (Document 3), PART 2, v0.2

Date: 2026-11-19. Status: APPROVED by Bernard on 2026-11-19 (see register entry DR-017). NOT FROZEN.
Part 1 v0.2 (approved 2026-11-19) governs design, estimands, inference and the gate. Part 2 covers preprocessing and the shortcut audit, models and ensembles, compute, reproducibility, governance and publication.
Labels: [APPROVED] decided by Bernard; [RECOMMENDED] proposed, not yet approved; [UNRESOLVED] open; [SIM] set by the Part 1 section 11 simulation. Tool and version names are candidates only; licences, CPU runtimes and versions are NOT verified.
Revision note (v0.1 to v0.2): exactly three corrections requested by Bernard: (1) simulation sequence in section 18; (2) test T3 in section 18; (3) definitions of M, R, K_in and M_g and the run-count formula in section 17. Nothing else was changed.
DUA note: the PPMI DUA text was received on 2026-11-19 and is reviewed in the separate PPMI Data Governance and Publication Addendum (ppmi-data-governance-addendum.md). Sections 14 and 19 are unchanged.
Approval note: Part 2 v0.2 was approved as a document on 2026-11-19 (DR-017). Items labelled [RECOMMENDED] form part of the approved protocol text; items labelled [UNRESOLVED] remain unresolved. Section 21 is to be read accordingly.

## 14. Governance gates before any data movement [APPROVED instruction: verify the DUA before cloud transfers; PPMI provisional]
Hard prerequisites (all UNRESOLVED): G-A the DUA and application rules have been read and eligibility of an independent researcher is confirmed; G-B cloud computing or third-party storage (Colab, Google Drive) is confirmed permitted, or an alternative compliant arrangement exists;
G-C the ethics or exemption determination required in the relevant jurisdiction is obtained or shown unnecessary (requirements depend on where the research is conducted; Bernard checks with the relevant regulator or an ethics committee); G-D storage plan fits the available disk.
Until G-A to G-D are met: no download of PPMI data, no transfer to any third-party service, no restricted data in AI chats, GitHub or notebooks.
Permitted now: synthetic-data work (the Part 1 simulation; compute benchmarks on randomly generated tensors), literature work, metadata-free code development and tests.
If cloud use is prohibited, or institutional sponsorship is required: present compliant options BEFORE any change to the study arrangements [APPROVED instruction]. Candidate options to be assessed with the DUA in hand (none chosen): request cloud permission in the application; compliant institutional or collaborative compute;
reduced-resolution or lighter models on local hardware (a scientific change needing Bernard's approval); a different compliant dataset (changes the study).

## 15. MRI preprocessing and shortcut audit [RECOMMENDED framework; specifics UNRESOLVED]
Principles: preprocessing is fixed per run configuration, identical across ensemble members, uses only training-fold statistics, and uses no dataset-derived template built from held-out data (a fixed public template is preferred).
Pipeline stages (candidate order): format and header check; quality control; bias-field correction; brain extraction; affine registration to a fixed template; resampling to a target resolution [UNRESOLVED; compute-driven]; intensity normalisation within the brain mask; crop or pad to a fixed shape; save compact arrays.
Candidate tools (to evaluate, not chosen): ANTs/N4 and ANTsPy, FSL, FreeSurfer-based tools, and learned brain-extraction tools. Licence, CPU runtime and reproducibility of each must be checked.
Preprocessing variants (to compare on development data only): P-min (no brain extraction), P-skull (brain-extracted), plus mask-dependent variants if the audit flags mask shortcuts. Rationale: preprocessing, notably skull-stripping contours, can create usable shortcuts in MRI classification (Tinauer et al., 2025, abstract-level evidence).
The primary preprocessing choice is made from development evidence before the freeze and recorded; it is not made from outer test results.
Shortcut audit (training-site data only, aggregate outputs only; presence of information is not proof of use [APPROVED principle]):
A1 site predictability from preprocessed images against a majority-class baseline; A2 probes using only the brain mask or its boundary, global intensity statistics, quality-control metrics, and age/sex, predicting diagnosis; A3 age, sex and field-strength balance by diagnosis and by site;
A4 comparison of preprocessing variants on validation data. Results inform the choice of preprocessing and the limitations section. A probe predicting diagnosis from non-pathological inputs above chance is reported as a shortcut risk, not as proof that the main model uses it.
[UNRESOLVED] defacing or other privacy handling of non-de-faced scans, subject to the DUA.

## 16. Model and training specification [RECOMMENDED framework; architecture and numbers UNRESOLVED, DR-010]
Selection procedure (replaces any fixed choice): (1) benchmark candidate compact 3D CNN families on synthetic tensors of the planned input shape to obtain memory and time per epoch; (2) develop on validation data and inner folds only, under a declared maximum number of configurations N_cfg [UNRESOLVED], all logged;
(3) freeze the specification before the gate runs. The study does not claim an optimal architecture.
Input: volume shape and resolution set by compute and the audit [UNRESOLVED]. Class imbalance: weighted loss or balanced sampling, one rule chosen in advance. Optimiser, learning-rate schedule, weight decay, batch size, epoch cap and early-stopping rule (on validation loss) are declared in the frozen configuration.
Augmentation: a small, declared set (for example small affine and intensity perturbations) identical across members; augmentations that mimic site differences are excluded from the primary analysis and may appear only as a declared sensitivity analysis.
Ensemble [RECOMMENDED]: M independent members trained on the SAME training split, differing in random seed (initialisation, data order, augmentation randomness). Cross-validation-fold ensembles are not used, because their disagreement conflates epistemic uncertainty with data exposure (Lost in the Folds, arXiv 2605.18329, segmentation, preprint).
M is [UNRESOLVED]: chosen from measured compute and a post-hoc member-subsampling analysis on validation predictions (subsets of the trained members) showing how rankings by entropy and mutual information change with M. M = 1 gives zero mutual information, and small M gives coarse disagreement estimates.
Per fold the ensemble writes per-member probabilities for validation, held-in test and held-out test participants. Predictions are participant-level data: stored privately, never in GitHub.
Calibration: none in the primary analysis; temperature scaling fitted on validation data only is a secondary analysis [Part 1 section 8].

## 17. Compute plan [UNRESOLVED; depends on G-B and measurement]
Resources (Bernard, 2026-11-19): ThinkPad T470s, i5-6300U, 8 GB RAM (WSL about 3.8 GiB), no discrete GPU, about 16 GiB free disk. Google Colab is the intended GPU resource if permitted; GPU model, VRAM and availability are not guaranteed and are recorded per run.
Local roles: coding, metadata inspection, cohort audit, lightweight preprocessing, statistics, simulations. Colab roles (only if G-B is met): heavy preprocessing and training.
Compute variables (each has one meaning; they are not interchangeable):
- M: number of members in each main ensemble (Part 1 sections 2 and 4, Step 5): networks trained on the same training split with different seeds; one ensemble per outer fold. [UNRESOLVED]
- K: number of outer folds (site groups). [UNRESOLVED]
- R: number of replicate outer experiments: independent repetitions of the entire outer evaluation (K ensembles of M members each) with new seeds and, where feasible, new seeded site groupings and held-in assignments (Part 1 section 6, which says "R replicate ensembles").
  R does not add members to an ensemble and does not apply to the gate. R = 1 means a single outer experiment. [APPROVED 2026-11-19: this definition was confirmed by Bernard; the value of R remains UNRESOLVED] No change to Part 1.
- K_in: number of inner site groups per outer fold in the gate (Part 1 section 10). [SIM]
- M_g: number of models trained for each inner gate fold. Gate models are separate from main-ensemble members and are never reused as members. If M_g > 1, their mean predicted probability is used for the inner prediction [to be confirmed; Part 1 section 10 does not specify; UNRESOLVED].
Run-count formula (counts of single-network trainings):
- N_main = R * K * M
- N_gate = K * K_in * M_g (the gate runs once per frozen model specification and is NOT multiplied by R)
- N_dev = development trainings, at most N_cfg configurations, each possibly more than one training
- N_train = N_main + N_gate + N_dev
Gate models train on subsets of the development pool, so their per-network cost differs from main members and is measured separately. The member-subsampling analysis (section 16) reuses trained members and adds no trainings.
Per-network time and memory come from the synthetic benchmark in milestone I1; total GPU-hours are then compared with what Colab can supply.
Storage estimate (an arithmetic estimate, not a PPMI fact): a 256 x 256 x 176 volume at 16-bit is about 23 MB uncompressed; hundreds of compressed volumes plausibly occupy several to about 14 GB, and derivatives multiply that. Compact derived arrays (for example 128 cubed at 16-bit, about 4 MB) are far smaller. A plan (external drive, streaming, or compact arrays) is needed before download [UNRESOLVED].
Colab realities: sessions end, GPUs vary. Every run must therefore be resumable (checkpoints at least each epoch), idempotent, and keyed by a configuration hash.
No silent reductions: any change to K, M, R, K_in, M_g, resolution or architecture is a logged protocol amendment before the freeze. Recommended order of acceptable reductions (a proposal, not approved): first fewer replicate experiments R, then lower resolution (re-running the audit), then fewer members M (not below a pre-set minimum),
and only last gate cost; K is reduced only if site structure forces it.

## 18. Reproducibility, tracking and testing [RECOMMENDED]
Configuration: one file per run (plain text, versioned) holding the seed hierarchy (master seed to site grouping, held-in assignment, splits and member seeds), preprocessing variant, model specification, training settings and fold index. Git commit hash recorded in every run.
Environment: Python version and pinned package versions in a lock file; GPU, driver and library versions recorded; note that GPU kernels may be non-deterministic, so determinism is verified on CPU with small synthetic inputs and GPU variability is reported.
Logging: local structured logs per run with aggregate metrics only; no third-party experiment tracker for anything participant-level. Notebook outputs are cleared before commit; scripts are preferred over notebooks.
Data manifest: participant lists are private and never committed. The repository holds only aggregate counts and a hash of the manifest; the data-cut date and download date are recorded.
Required automated tests on synthetic data (written and run by Bernard):
T1 no participant appears in both training and any test role within a fold; T2 held-out-site participants' sites are absent from that fold's training and validation sets;
T3 (a) every eligible participant has exactly one held-out-site prediction, and no participant has more than one prediction in either arm; (b) every participant with an eligible held-in assignment (Part 1 section 4, Step 3) has exactly one held-in prediction and exactly one held-out-site prediction and is included in the paired analysis;
 (c) every participant with no eligible held-in fold has zero held-in predictions and exactly one held-out-site prediction, is flagged as excluded from the paired analysis, and is counted in the reported exclusions; (d) counts reconcile: eligible participants = paired participants + participants without an eligible held-in assignment;
T4 a(i) never equals the participant's site group; T5 site s keeps at least n_site_min training participants in fold a(i); T6 risk, oracle and capture formulas reproduce hand-computed toy cases; T7 entropy and mutual-information identities (MI >= 0, MI = 0 for one member, binary entropy equivalence);
T8 identical seed gives identical CPU predictions; T9 a random-label canary returns AUROC near 0.5, and a synthetic site-shortcut scenario shows the expected held-out degradation.
Simulation sequence [RECOMMENDED]; Part 1 section 11 is unchanged and this paragraph only sequences its execution.
- Stage S-I (initial simulation): runs on the laptop with synthetic data and no cohort information, using plausible scenario grids for number of sites, site-size imbalance, diagnosis ratios, classifier AUROC, K and other factors of Part 1 section 11. Purpose: assess the candidate inference procedures and the gate under the real pipeline structure, and identify which cohort-audit outputs and minimum precision requirements matter.
- Stage S-II (cohort-informed simulation): rerun after the permitted metadata-only cohort audit (I4) using site-size and diagnosis patterns taken from the audit, subject to the governance gates G-A to G-D.
- All final numeric parameters (K, c*, n_site_min, f_val, S_min, delta, equivalence margins, K_in, B, R) and the choice of inference procedure are established from S-II before the protocol freeze. S-I results are provisional guidance only.
Milestones (code is written and run by the investigator): before any real data: I1 compute benchmark on synthetic tensors; I2a stage S-I simulation; I3 leakage and metric test suite.
After access and gates: I4 metadata-only cohort audit; I2b stage S-II simulation; I5 preprocessing development; I6 gate (parameters fixed from S-II before it runs); I7 freeze; I8 outer evaluation.
Public non-restricted MRI samples for pipeline testing without PPMI are possible but their availability and licences are NOT verified.

## 19. Governance and publication conditions [UNRESOLVED; DUA review in progress]
Checklist, all pending the DUA: local download and storage; Colab, Drive or other cloud processing; AI-assisted processing (no participant data in AI chats regardless); sharing aggregate results and derived data; ethics or exemption status; manuscript notification and acknowledgement (public policy describes acknowledgement text with the data-retrieval date and RRID:SCR_006431, and committee notification; to be confirmed against the DUA);
release of code (proposed MIT, subject to dependency compatibility), configurations and aggregate results; release of trained weights.
Default positions [RECOMMENDED]: code and configurations are public; participant-level data, predictions and scans are never public; weights are not released unless the DUA explicitly permits and privacy risk is assessed; code release does not imply data access.

## 20. Limitations specific to Part 2
Single dataset and cohort; compute-constrained architecture and resolution; preprocessing choices may encode shortcuts; the audit shows presence not causal use; conditional inference does not capture retraining variability; held-out-site signal may be weak (gate).

## 21. Status summary
APPROVED: instructions to verify the DUA and cloud permission before transfer, not to assume ensemble size or architecture, and to design around laptop plus Colab while preserving validity.
RECOMMENDED (not approved): everything labelled [RECOMMENDED] above, including the governance gates G-A to G-D, the audit design, same-split seed ensembles, the simulation sequence, the order of acceptable compute reductions, and the default positions on release.
UNRESOLVED: eligibility, ethics, cloud permission, storage, M, R, K, K_in, M_g (including how gate models are combined), architecture, resolution, preprocessing variant, N_cfg, all [SIM] parameters.
