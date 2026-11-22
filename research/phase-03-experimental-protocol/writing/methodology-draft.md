# Methodology Draft (DRAFT v0.1, 2026-11-19)

Manuscript-style text for the planned study. It describes planned methods only; no experiment on real data has been run. Items in square brackets are to be completed after data access and the cohort audit. Every statement maps to Document 3 (Parts 1 and 2) and its decision register.

## Study design
We will conduct a retrospective evaluation of the reliability of ensemble predictive uncertainty for Parkinson's disease (PD) versus healthy-control (HC) classification from baseline 3D T1-weighted structural MRI. The same trained ensembles are evaluated on held-in-site participants (participants from sites represented in training who were excluded from training) and on held-out-site participants (all participants from sites withheld from development). The analysis plan was specified before any outcome analysis and is frozen by a tagged version of the protocol before outer-fold results are examined [freeze tag and date].

## Participants and data
Data come from the Parkinson's Precision Medicine Initiative (PPMI) [official study name and data-cut date to be confirmed from the publication policy]. One baseline 3D T1-weighted scan per participant is used. PD and HC status follow the study's cohort assignment at the data cut; other cohorts (prodromal, genetic and non-manifesting carrier groups, among others) are excluded. Participants without a site identifier, with failed preprocessing or quality control, or with duplicate records are excluded, and every exclusion is counted. [Cohort counts, site-by-diagnosis distribution and scanner characteristics to be reported from the audit.]

## Preprocessing and shortcut audit
Preprocessing is fixed per configuration, identical across ensemble members, and uses only statistics from the training data of each fold [tools, versions and target resolution to be specified]. Because preprocessing choices such as brain extraction can introduce usable non-clinical cues, preprocessing variants are compared on development data only, and an audit on training-site data examines site predictability from images and from non-pathological inputs (mask, intensity statistics, quality metrics, age and sex). Such probes show the presence of information; they are not taken as evidence that the classifier relies on it.

## Evaluation design
Sites are partitioned into K groups [K to be set after the audit and simulation]. In outer fold k all participants of group k are held-out-site test participants, so each participant is a held-out test participant exactly once. Each participant also receives exactly one held-in test fold chosen at random from the other folds, subject to the participant's site retaining a minimum number of training participants. The remaining participants form a development pool, split at participant level (stratified by site and diagnosis) into training and validation sets. Validation data are used only for early stopping, calibration and thresholds. One ensemble per fold evaluates both the held-in and the held-out participants of that fold.

## Models and ensembles
Each fold's ensemble consists of M independently trained compact 3D convolutional networks trained on the same split and differing only in random seed [M, architecture and resolution to be fixed from measured compute and development data]. Cross-validation-fold ensembles are not used, because their disagreement conflates epistemic uncertainty with differences in data exposure.

## Uncertainty scores
For an ensemble with mean predictive probability, we compute predictive entropy of the mean (the primary score), mutual information, expected member entropy and mean per-member confidence. In binary classification, predictive entropy of the mean and the maximum confidence of the mean rank participants identically, so they are not treated as separate comparators.

## Outcomes and hypotheses
Errors are the positive class. H1: error-detection AUROC for predictive entropy is higher held-in than held-out (difference D1). H2: the fraction of the oracle-achievable selective-risk reduction captured at a fixed coverage, G(c), is higher held-in than held-out (difference D2; c = 0.8 provisional [final operating point to be stated]). H3: the proportion of errors that are confident with low ensemble disagreement, with thresholds from validation data, is higher held-out than held-in (difference D3). H4 (exploratory): mutual information does not rank errors better than predictive entropy. Predictions are directional, tests two-sided, with Holm adjustment across D1 to D3 at alpha 0.05. We also report absolute selective risk, overall error prevalence, AUPRC with prevalence, calibration and classification metrics. The normalisation in G(c) does not remove prevalence differences between arms, and results are interpreted accordingly.

## Statistical inference
Metrics are ranked and thresholded within each fold and arm and pooled as counts, so scores from different ensembles are never compared directly. Inference is conditional on the fitted ensembles: it reflects sampling of participants and sites and does not include retraining variability, which is reported descriptively across R independent repetitions of the full evaluation. Because there is no unbiased variance estimator for cross-validated performance in general, the interval procedure was chosen by simulation against pre-specified coverage and error criteria [final procedure and its simulation performance to be reported].

## Feasibility gate
Before testing H1 to H3, a pre-specified gate based on inner site-grouped cross-validation within the development data checks that held-out-site classification carries enough signal. The gate is global (all folds proceed or none) and uses no outer test participants. If it fails, uncertainty hypotheses are not tested and the negative finding about task signal is reported, together with descriptive outer-fold classification results [delta and bound procedure to be reported].

## Simulation-based planning
Operating characteristics of the procedures and the gate were studied in synthetic data with site structure and an optional site-correlated shortcut, using the real evaluation pipeline, and refined with cohort-informed settings after the metadata audit [to be summarised].

## Reproducibility and data governance
Runs are configured by versioned files with a seed hierarchy; environments, hardware and commit hashes are recorded; automated tests verify leakage controls (participants appear in one role per fold; held-out sites are absent from training; role counts reconcile). Participant-level data are never placed in the public repository. Use of data follows the PPMI Data Use Agreement [ethics determination and compute arrangements to be stated]. Code and configurations will be released; participant-level data, predictions and model weights are not released unless permitted by the agreement.
