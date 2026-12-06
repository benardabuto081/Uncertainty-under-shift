# Research Decisions Register

Status key: PROPOSED | APPROVED | VERIFIED | OPEN

## DR-001 Revised working research question (APPROVED, 2026-11-18)
In Parkinson's disease versus healthy-control T1-weighted MRI classification, how does the
effectiveness of ensemble-based uncertainty measures for identifying incorrect predictions and
supporting selective prediction differ between held-in-site and held-out-site evaluation, and what
proportion of held-out-site errors remain confidently predicted with low ensemble disagreement?
- Replaces the original provisional question (see initial audit below).
- Remains open to refinement if the full-text literature review gives a substantive reason.

## DR-002 Methodological principles (APPROVED, 2026-11-18)
1. Pre-specified feasibility gate on task signal before interpreting uncertainty performance.
2. Held-in and held-out sites evaluated with the SAME trained ensembles; held-in evaluation
   participants excluded from training.
3. Report classification performance and error prevalence alongside uncertainty metrics.
4. Compare predictive entropy, mutual information and max softmax confidence; MI not privileged.
5. Risk-coverage central; AURC proposed primary outcome; error-detection AUROC and AUPRC
   complementary. Endpoint hierarchy to be justified in the protocol before results are examined.
6. Shared confident errors = proportion of errors that are confident with low disagreement,
   compared held-in vs held-out.
7. Site-level clustering in statistical inference.
8. Quantify actual magnitude of site-related shift; do not assume PPMI provides strong shift.

## DR-003 Research gap (OPEN)
Not established. Interim view: combination appears unaddressed in sources found so far; systematic
neuroimaging selective-prediction search and remaining full-text checks outstanding.

## DR-004 Dataset (OPEN)
PPMI provisional. Cohort size, site count and site-by-diagnosis distribution unknown until access.
Owner is obtaining the Data Use Agreement. No participant data in chat, GitHub or unapproved tools.

## Initial audit findings (2026-11-18)
- Original primary outcome (delta in MI error-detection AUROC) confounded by differing error rate and
  class balance between conditions -> replaced by principles above.
- Original H3 near-tautological (shared errors have low MI by construction) -> reframed in DR-002.6.
- Task signal for PD vs HC on T1 MRI is weak across sites in the literature -> feasibility gate.
- Few sites weaken participant-level bootstrap inference -> site-level clustering.

## Bibliographic corrections
- Vigneshwaran et al. 2026: MIDL 2026 (8th), PMLR 301:1653-1668, published 2026-05-18.
  https://proceedings.mlr.press/v301/vigneshwaran26a.html (an aggregator lists it as MIDL 2025; unresolved).
- Wimmer, Bischl, Bothmann: ICLR 2025 SCSL workshop paper, arXiv:2502.09137. Synthetic MNIST only.
- Souza et al. 2024: IEEE JBHI 28(4):2047-2054; 1880 scans, 41 centres (multi-study, not PPMI alone).
- Aperstein et al.: arXiv:2509.10348 titled "Multi-pathology Chest X-ray Classification with Rejection
  Mechanisms"; Scientific Reports status and title UNVERIFIED.
- Kina & Petersen: arXiv:2609.07922; venue unverified.

## DR-003 UPDATE: Phase 1 closed (APPROVED by Bernard, 2026-11-18)
Phase 1 search closed after Passes 1-4 with the hedged claim wording in search-log.md. Limitations carried forward:
non-exhaustive web-based search, single screener, abstract-level reading of several CLOSE-PENDING items
(Franklin Open 17:100743; multimodal AD/PD Sci Rep study; Vigneshwaran 2026; Aperstein publication status).
Reopen only if full-text reading shows a NEAR-IDENTICAL competitor.

## DR-005 Working title (PROPOSED, 2026-11-18)
Replace "When Uncertainty Fails in Medical Imaging" (presupposes the result) with a neutral title, e.g.
"Does ensemble uncertainty identify errors under site shift? A held-out-site evaluation in Parkinson's disease T1 MRI classification".
Status: awaiting Bernard's decision.

## DR-006 Hypotheses H1-H3 operationalised (PROPOSED, 2026-11-18)
See research/phase-02-research-gap/research-gap-analysis.md section 8. Endpoint hierarchy to be fixed in Phase 3 before data inspection.

## DR-007 PPMI feasibility (OPEN, 2026-11-18)
Public secondary sources describe a multi-site baseline T1 protocol; feasibility for held-out-site evaluation is NOT established. Go/no-go at the cohort audit using the outputs in
research/phase-03-experimental-protocol/dataset-feasibility-assessment.md. Dependencies on Bernard: DUA text, independent-researcher eligibility, ethics determination, hardware details.

## DR-005 UPDATE: Working title APPROVED (Bernard, 2026-11-18)
Does Ensemble Uncertainty Identify Errors Under Site Shift? A Held-Out-Site Evaluation in Parkinson's Disease T1 MRI Classification.

## DR-006 UPDATE: Hypotheses APPROVED WITH REFINEMENT (Bernard, 2026-11-18)
H1-H3 primary, H4 exploratory. Refinements: H1 separates error-detection AUROC (prevalence-invariant) from prevalence-sensitive AUPRC, which is always reported with
error prevalence; risk-coverage includes an explicit random-abstention baseline; H2 specifies the exact risk-reduction calculation; H3 defines confidence and low disagreement
with thresholds set without held-out-site outcomes; all inference is site-cluster aware. Two-sided analysis, pre-specified directional predictions and explicit refutation
criteria retained. Endpoint hierarchy and operational definitions frozen in the protocol before outcome analysis. Positive, null and negative results are all acceptable.

## DR-008 Correction of earlier statement on AUROC (ACCEPTED, 2026-11-18)
The initial audit said error-detection AUROC is confounded by error prevalence. That was inaccurate: AUROC is rank-based and prevalence-invariant. Error-rate dependence applies to
AUPRC, raw selective risk and AURC. Document 2 H1/H2 wording is superseded (see protocol-change-log.md).

## DR-009 Score set and primary score (PROPOSED)
In binary classification predictive entropy of the ensemble mean and max softmax confidence of the ensemble mean give identical rankings. Compared scores: total uncertainty
(predictive entropy), mutual information, expected member entropy, mean per-member confidence. Primary score for H1: predictive entropy.

## DR-010 Ensemble size and architecture not assumed (APPROVED instruction, 2026-11-18)
Five members and a particular 3D CNN are not fixed. Ensemble size and architecture are decided from the audited data and measured compute, and documented in Part 2.

## DR-011 Feasibility gate design (PROPOSED)
Gate evaluated by an inner leave-site-out cross-validation within training sites; outer held-out sites untouched until the gate passes. Numeric thresholds only after precision simulation.

## DR-012 Governance stop condition (PROPOSED)
No restricted data on Google Colab, Google Drive or any third-party service until the PPMI DUA and any access conditions have been read and cloud use is confirmed permitted.
Independent-researcher eligibility is NOT established; public FAQ language is ambiguous. If an institutional sponsor is required, compliant options will be presented before any change to arrangements.

# REGISTER REVISION 2026-11-19 (supersedes the DR-005, DR-006, DR-008, DR-009, DR-010, DR-011 and DR-012 entries committed in e04eb19; earlier text kept for history)

## APPROVED BY BERNARD
- DR-001, DR-002, DR-003: approved (dates as committed, 2026-11-18; date confirmation pending).
- DR-005 Working title approved 2026-11-19: Does Ensemble Uncertainty Identify Errors Under Site Shift? A Held-Out-Site Evaluation in Parkinson's Disease T1 MRI Classification.
- DR-006 Hypotheses approved with refinement 2026-11-19: H1-H3 primary, H4 exploratory; H1 separates prevalence-invariant error-detection AUROC from prevalence-sensitive AUPRC (always reported with error prevalence);
  risk-coverage includes a random-abstention baseline; H2 specifies the exact risk-reduction calculation; H3 thresholds set without held-out outcomes; inference accounts for site clustering; two-sided analysis, pre-specified directions and refutation criteria retained.
  Addendum 2026-11-19: oracle-normalised G(c) retained and not described as eliminating prevalence differences; G(c), R(c), R_all always reported; c = 0.8 provisional; Holm across D1-D3 at two-sided alpha = 0.05; simulation reflects the actual structure; endpoints, estimands, thresholds, aggregation and inference frozen before outer-fold outcomes.
- DR-010 (instruction) approved 2026-11-19: do not assume five members or a particular 3D CNN before the cohort audit and compute assessment.
- Standing instructions approved 2026-11-19: PPMI provisional; verify the DUA before any cloud transfer; keep approved, recommended and unresolved distinct.
- With approval of Document 3 Part 1 v0.2 on 2026-11-19: DR-011 feasibility gate G1 (global, all-or-nothing, from inner site-grouped cross-validation; numeric parameters [SIM]; descriptive outer reporting after failure);
  DR-013 single-assignment cross-fitting evaluation structure; DR-014 aggregation rules (within fold-arm ranking, pooled counts); DR-015 conditional-on-fitted-ensembles estimand and inference framework (procedure to be chosen by simulation);
  DR-016 freeze mechanics (git tag before outer endpoints computed). DR-012 governance stop condition (no restricted data on Colab, Drive or any third-party service until the DUA is read and cloud use is confirmed permitted).

## ACCEPTED CORRECTION (not a research decision)
- DR-008 In binary classification, predictive entropy of the ensemble mean and maximum softmax confidence of the ensemble mean rank identically.

## PROPOSALS, NOT YET APPROVED
- DR-009 Score set (u_H, u_MI, u_A, u_MMC) and primary score u_H. Requires Bernard's explicit approval before the protocol freeze.

## UNRESOLVED
- DR-004 dataset choice; DR-007 PPMI feasibility (go/no-go at cohort audit); DR-010 ensemble size and architecture; K, site grouping, minimum site size, validation fraction, S_min, delta, equivalence margins, K_in, M_g, R, B;
  inference procedure and Holm p-value mechanics; PPMI eligibility for an independent researcher; ethics determination; cloud permission; storage plan; compute adequacy.

# REGISTER REVISION 2026-11-19 (b) (supplements the revision of 2026-11-19 above; earlier entries remain for history)

## APPROVED BY BERNARD
- DR-009 Score set and primary score. Approved; recorded from Bernard's statement of 2026-11-19. Primary score for H1 is predictive entropy of the ensemble mean; comparators are mutual information, expected member entropy and mean per-member confidence.
- DR-017 Document 3 Part 2 v0.2 approved 2026-11-19, subject to verification checks, which passed. Items labelled [RECOMMENDED] in Part 2 form part of the approved text; items labelled [UNRESOLVED] remain unresolved. The three requested corrections (simulation sequence, test T3, compute variables and run-count formula) are in the approved file.
- DR-018 Definitions confirmed 2026-11-19. R is the number of independent repetitions of the complete outer evaluation (new seeds and, where feasible, new site groupings and held-in assignments); it does not add ensemble members. M is the number of members per ensemble. The gate is not multiplied by R. The value of R remains unresolved.
- DR-019 Placement of governance material 2026-11-19. DUA-driven governance and publication material is kept in the separate PPMI Data Governance and Publication Addendum; Part 2 sections 14 and 19 are not revised. The addendum content is PROPOSED, not approved.
- DR-021 Delegation 2026-11-19. Bernard instructed that work proceeds without waiting for approval unless a decision is critical. Ordinary, reversible methodological and implementation decisions are adopted and recorded without waiting. Decisions on the research question, primary contribution, clinical task, dataset, scope, major design, publication or data release, governance or ethics, and expenditure still require Bernard's approval.
- Part 1 v0.2 is preserved unchanged.

## ADOPTED UNDER DELEGATED AUTHORITY (reversible before the freeze; Bernard may override)
- DR-020 Interval-selection criteria of the simulation specification section 8 (coverage at least 0.93 for nominal 95% intervals in every scenario with at least 10 sites and K = 5; Holm type I error at most 0.06 in null scenarios; smallest median width among acceptable procedures) are adopted on 2026-11-19 and fixed before any full-grid run.
- DR-022 Implementation deviations from the simulation specification: P2 implemented as bootstrap standard error with a t critical value; P6 deferred to a later task (see the implementation notes in the specification).

## PROPOSED, NOT YET APPROVED
- Contents of the PPMI Data Governance and Publication Addendum (P-1 to P-12).

## UNRESOLVED
- DR-004 dataset choice; DR-007 PPMI feasibility; DR-010 ensemble size and architecture; value of R; K, site grouping, minimum site size, validation fraction, S_min, delta, equivalence margins, K_in, M_g (and how gate models are combined), B; final inference procedure and Holm p-value mechanics;
  PPMI committee decision on the application; institutional or ethics determination; cloud permission; storage plan; compute adequacy; whether aggregate outputs may be entered into AI tools.

## ADOPTED UNDER DELEGATED AUTHORITY, 2026-11-19 (c) (reversible before the freeze; Bernard may override)
- DR-023 Stage S-I run plan: 12-scenario core design (four shift levels including an added extreme level), 100 replicates per scenario at B = 300 first, extendable to 200; 72-scenario grid not run. Reason: measured cost of about 5.6 s per replicate on the project laptop made the full grid infeasible. Recorded in the amendment of 2026-11-19 in simulation-specification.md.

## ADOPTED UNDER DELEGATED AUTHORITY, 2026-11-19 (d) (reversible before the freeze; Bernard may override)
- DR-024 H2 endpoint study. Alternative forms of the selective-prediction contrast (capture at coverage 0.5, 0.7, 0.8, 0.9 and an area-based capture) are evaluated on synthetic data only, on the same datasets and fitted ensembles as the main run. Selection rule fixed before results: keep nominal interval coverage of at least 0.93 in scenarios at or above the strong shift level, then choose the smallest median width relative to the true effect. The coverage value c = 0.8 in H2 was approved as provisional subject to simulation (DR-006 addendum); the hypothesis structure and Holm family are unchanged. Any change of the H2 endpoint will be logged in protocol-change-log.md before real data are used.
- DR-025 Additional candidate interval procedures P1b (percentile) and P2b (standard error with t critical value) that resample whole sites only. Reason: in an early synthetic run the two-stage procedures P1 and P2 covered about 100% at nominal 95% with intervals roughly 30 to 50% wider than the jackknife, consistent with within-site variability being counted twice; this is a hypothesis to be judged by the section 8 criteria, not a finding. Part 1 section 9 lists the procedures as candidates to be chosen by simulation, so no approved decision changes. P1 to P3 results are unchanged (checked by test with identical seeds). The original core run (P1 to P3 only) was stopped and replaced by an extended run that reproduces P1 to P3 and adds P1b and P2b.
- DR-026 Run plan. Extended core run at 100 replicates per scenario (B = 300); if informative, extended to 1000 replicates per scenario with the same seed, B and configuration; final numeric parameters are still taken from Stage S-II after the cohort audit.

## ADOPTED UNDER DELEGATED AUTHORITY, 2026-11-19 (e) (reversible before the freeze; Bernard may override)
- DR-027 Interval procedures after first-pass screening (100 replicates per scenario, 12 core scenarios, synthetic data). P1b eliminated (D3 clearly below 0.93 in 3 of 12 scenarios; pooled coverage 0.875 to 0.945). P1, P2, P2b and P3 carried to a strict pass at higher replicate counts; the specification section 8 criteria are applied strictly there. Observations (hypotheses to test, not conclusions): two-stage procedures P1 and P2 are conservative (pooled coverage 0.95 to 1.00, null family-wise error about 0.003) with intervals about 25 to 40% wider than P2b and P3 and correspondingly lower power; P2b and P3 are near nominal with several cells below 0.93 at the point estimate that 100 replicates cannot resolve.
- DR-028 Provisional gate delta of 0.05, to be confirmed or changed in the cohort-informed Stage S-II. Basis: the gate statistic tracked the true held-out AUROC of the outer ensembles to within about 0.02 in the first pass. Not a final value.
- DR-029 Extension plan: core run extended to 500 replicates per scenario, then 1000 if needed, same seed, B and configuration. Next code task adds larger-N scenarios (to quantify the sample size needed to detect D1 and D2) and a shared-deterministic-shortcut scenario (the generator does not yet represent the regime H3 concerns).

## PROPOSED, AWAITING BERNARD'S APPROVAL (does not block other work)
- DR-030 H2 primary endpoint: area-based capture (G_aurc) in place of G(0.8). Evidence from the first-pass endpoint study (6 strong and extreme scenarios, 100 replicates each; interval from a conservative two-stage percentile bootstrap): median width relative to true effect 2.3 for G_aurc, 2.6 for G(0.5), 5.0 for G(0.7), 5.7 for G(0.8), 7.0 for G(0.9); sign detection 0.23 for G_aurc versus 0.06 for G(0.8); no cell clearly below 0.93. This changes the type of the primary endpoint, so it requires approval. Until approved, G(0.8) remains the approved primary estimand and G_aurc and G(0.5) are secondary. No change is made to the protocol until approved.

# REGISTER REVISION 2026-11-23 (PPMI access)

## FACT RECORDED
- DR-031 PPMI data access approved by the PPMI committee (notification received 2026-11-23; account established). Gate G-A (DUA read and eligibility) is met. The approval followed an application naming the Open University of Kenya as the institution (student affiliation); the project itself is independent research without institutional sponsorship.
- Gates G-B (cloud compute), G-C (institutional or ethics determination) and G-D (storage plan) remain unresolved. No PPMI data are downloaded, stored or processed until G-C has an answer and the safeguards below are in place. Credentials and login links are not recorded in this repository.

## ADOPTED AS INTERIM OPERATING RULES (compliance-protective; Bernard may override)
- DR-032 Until PPMI replies in writing, the proposed addendum rules P-1 to P-12 are followed in practice: no participant-level data and no PPMI-derived outputs, including aggregate counts and metrics, are entered into any AI tool; no PPMI data on Colab, Google Drive or any third-party platform; full-disk encryption before any PPMI file is stored locally. Formal approval of the addendum text remains Bernard's decision.

## ACTIONS OPEN
- Written determination from the institution on whether review, exemption or notification is needed (G-C).
- Confirmation that full-disk encryption is on for the laptop (addendum P-11).
- Written PPMI answers to the four questions drafted on 2026-11-23: cloud compute; aggregate outputs and AI tools; sharing outputs and models; format of derived outputs.
- Portal documentation review: accessible data categories, site and cohort field names, data version label, MRI download method and series naming, defacing status.

# REGISTER REVISION (c) after PPMI access approval (supersedes nothing; dates in earlier revision headings are nominal, see correction)

## DATE CORRECTION
Revision headings labelled 2026-11-19 (b), (c), (d), (e) and 2026-11-23 record work committed on the dates shown by git history (git log --date=short); commit dates are authoritative. The date of the PPMI access notification is the date of the notification email, not recorded here.

## DECISIONS STATED BY BERNARD (recorded as stated; risks noted)
- DR-033a Training compute: Colab will be used for training. Review of Google's published Colab terms (documentation only): notebooks are stored in Google Drive; AI features collect prompts and generated output that Google uses to improve its products and machine-learning technologies, may be read by human reviewers, and are retained for up to 18 months without deletion on request; the treatment of uploaded data files was not established. Appendix A of the PPMI DUA bars third-party resources that retain user content that is shared or used to train public-facing models and treats an opt-out as insufficient. Compliance of Colab was therefore not established by this review. DR-012's condition (cloud use confirmed permitted) is not met. PPMI was not asked for confirmation (Bernard's decision). Risk accepted by Bernard: termination of access and possible damages under the DUA.
- DR-033b Practice if Colab is used (proposed safeguards, not approved): AI features off; no Google Drive mounting for PPMI data; data on ephemeral runtime storage only, deleted after each session; notebooks and scripts with outputs stripped and no participant-level printing; only minimum preprocessed arrays uploaded, no raw files with headers.
- DR-033c PPMI clarification email: not sent (Bernard's decision). Consequence: the question whether aggregate PPMI-derived outputs may be discussed with an AI assistant is unanswered, so the interim rule DR-032 stands (no PPMI-derived numbers in AI tools).
- DR-033d Model weights: Bernard intends to publish trained weights. The DUA Appendix A states that models trained on participant-level data may only be shared through MJFF-approved methods and that processed participant-level data may not be shared. Public release of weights is therefore not executable on a public repository without MJFF approval. Status: intent recorded; release blocked pending an MJFF-approved method. Code, configurations and aggregate results remain open-source as planned.
- DR-033e Institution: Bernard is in discussion with the Open University of Kenya about formally conducting the research as an undergraduate researcher under the school; the project remains independent in scientific direction. Institutional rules and any review requirements are not yet determined (gate G-C open); the school's written answer is the proposed gate before any PPMI download.

# REGISTER REVISION (d) (decisions taken under Bernard's standing delegation, recorded in his name)

Convention: Bernard instructed that, other than the decision to use Colab for training, decisions are taken on his behalf and recorded as his. Entries below marked DELEGATED were taken this way; entries marked STATED were stated by Bernard directly. Delegated decisions are reversible by Bernard at any time before the protocol freeze, and are marked as such where they concern the protocol.

- DR-034 STATED. Trained model weights are not released publicly (supersedes the intent recorded in DR-033d). Sharing of weights, if ever wanted, only through a method approved by the data provider. Code, configurations, documentation and permitted aggregate results remain open-source as planned.
- DR-035 DELEGATED. No further correspondence with PPMI is planned; decisions follow the Data Use Agreement text. The interim rule DR-032 stands: no PPMI-derived outputs, including aggregate counts and metrics, are entered into AI tools. The cohort audit is run locally by Bernard against pre-specified decision rules; only pass or fail outcomes are reported outside the local environment.
- DR-036 DELEGATED. Practice for Colab use (safeguards of DR-033b adopted): AI features off; no Google Drive mounting for PPMI data; ephemeral runtime storage only, deleted after each session; notebook outputs stripped and no participant-level printing; only minimum preprocessed arrays uploaded, no raw files or headers. Colab compliance with Appendix A of the Data Use Agreement was not established by documentation review (see DR-033a); risk remains with the project owner.
- DR-037 DELEGATED. No PPMI file is downloaded until the Open University of Kenya's written answer on institutional requirements is received (gate G-C). No purchase of compute or storage is made; the storage plan (G-D) is to use compact derived arrays and streaming. Reversible by Bernard.
- DR-038 DELEGATED. The PPMI Data Governance and Publication Addendum is adopted, except P-4 and P-5 (cloud restrictions), which are superseded by DR-033a and DR-036. Items P-1 to P-3 and P-6 to P-12 apply.
- DR-039 DELEGATED. Interval procedure: P2 (two-stage site-then-participant bootstrap standard error with t critical value on S - 1 degrees of freedom) is primary; P3 (delete-one-site jackknife) is a sensitivity analysis; P1, P1b and P2b are dropped from further runs. Basis: screening of two synthetic runs (core, 12 scenarios, about 213 to 500 replicates each; shared-shortcut, 4 scenarios, 100 replicates each). P2 was the only procedure with no flagged cell in either run; P3 under-covered D1 in the shortcut scenarios (pooled coverage about 0.87); P1, P1b and P2b under-covered D3. Strict criteria are applied at the cohort-informed stage; the choice may change if the strict pass disagrees.
- DR-040 DELEGATED. H2 primary endpoint: area-based capture G_AURC = (R_all - AURC) / (R_all - AURC_oracle), pooled by fold-arm size with seeded random tie-breaking, held-in minus held-out; G(0.8) and G(0.5) are secondary. Supersedes the proposal DR-030 and the provisional c = 0.8 of DR-006. Basis: endpoint study (6 strong and extreme scenarios, 100 replicates each): median interval width relative to the true effect 2.3 for G_AURC versus 2.6, 5.0, 5.7 and 7.0 for G(0.5), G(0.7), G(0.8) and G(0.9); sign detection 0.23 versus 0.06 for G(0.8); no cell clearly below 0.93. Made before any real data exist; logged in protocol-change-log.md and as an amendment to Part 1.
- DR-041 DELEGATED. Gate: in synthetic runs the gate statistic tracked the true held-out AUROC (0.634 versus 0.655 in the shortcut set), but a one-sided 95% lower bound passed only 37 to 39% of the time at delta = 0.05 when the true AUROC cleared the threshold by about 0.10 (N about 800, 20 to 40 sites). The one-sided level and delta are therefore not final. Provisional delta of DR-028 stands; the level and delta are set at the cohort-informed stage from the pass-probability curve by true AUROC (gate_curve.py), with false passes in the low-AUROC bins and false stops in the high-AUROC bins both considered.
- DR-042 DELEGATED. Repository practice (documentation/working-practice.md): commit after each meaningful unit of work and push at session end and after milestones; the remote repository is private until a release review before submission; a pre-push check blocks scans, weight files, participant-like tables and credential-like text.

# REGISTER REVISION (e)

- DR-043 STATED. Bernard states that the project is independent research by a student of the Open University of Kenya, that the department is aware, that it is not a university project, and that no institutional inquiry or approval is being sought. Gate G-C is closed on that basis (project owner's determination). The condition in DR-037 (wait for the school's written answer before any download) is withdrawn, and DR-033e is superseded. Remaining preconditions before any PPMI download are the safeguards of DR-038 and DR-036 (notably full-disk encryption of the laptop, addendum P-11, and the Colab practice).
- DR-044 STATED. No further inquiries to PPMI, the institution or other parties are planned. Questions that documentation cannot settle are resolved by adopting the more cautious option and recording the assumption. Standing assumption in force: no PPMI-derived numbers, including aggregates, are entered into AI tools (DR-032, DR-035).

# REGISTER REVISION (f) (decisions taken under Bernard's standing delegation, recorded in his name; reversible before the freeze)

- DR-045 DELEGATED. Gate parameters (provisional until the cohort-informed stage): one-sided level 10% (previously 95% lower bound) and delta = 0.05. Basis: pass probability by true held-out AUROC in two synthetic runs (core and shared-shortcut, 2967 replicates pooled; bins pool scenarios with different site counts and sizes): at delta = 0.05 and level 10%, pass rate 0.055 for true AUROC below 0.55, 0.127 for 0.55 to 0.60, 0.591 for 0.60 to 0.65, 0.917 for 0.65 to 0.70; at level 5% the corresponding rates were 0.026, 0.062, 0.488, 0.884. Correction: the statement in DR-041 that the gate was too strict at N about 800 came from averaging replicates with very different true AUROC and is withdrawn; the gate behaves as a sensible test. Final level and delta are set from a curve computed at the real site counts.
- DR-046 DELEGATED. Interval diagnostics (shortcut set, P2): bias in D1 to D3 is small (at most 0.17 of the error SD); under-coverage of D3 at 20 sites reflects an underestimated standard error (ratio of implied standard error to the observed error spread 0.73 to 0.85 at 20 sites, 0.88 to 1.01 at 40 sites). Caveat adopted: with about 20 sites or fewer, D3 intervals are expected to under-cover; the cohort-informed simulation measures the shortfall at the real site counts and a variance inflation factor is adopted before the freeze if the shortfall is material. No untested interval construction is introduced.
- DR-047 DELEGATED. Cohort audit (implementation/audit): requirements R1 to R6 with thresholds fixed before any data were seen and committed in audit_config.json: at least 10 evaluable sites (at least 20 participants and at least 5 of each diagnosis each); at least 300 participants in evaluable sites; a split into 5 site groups each with at least 40 participants and at least 10 of each diagnosis; at least 90% of eligible participants with a baseline 3D T1 scan; at most 5% missing site identifier and at most 10% missing age or sex; PD fraction between 0.25 and 0.75 overall and at least 0.15 in each group. Output shared outside the investigator's environment is limited to PASS or FAIL per requirement and an overall GO or NO-GO. If the result is NO-GO, thresholds are not loosened after the fact: PPMI alone is declared infeasible for the pre-specified design and alternatives are weighed (DR-007). Download order: metadata tables first; images only after an overall GO.

# REGISTER REVISION (f) (decisions taken under Bernard's standing delegation, recorded in his name; reversible before the freeze)

- DR-045 DELEGATED. Gate parameters (provisional until the cohort-informed stage): one-sided level 10% (previously 95% lower bound) and delta = 0.05. Basis: pass probability by true held-out AUROC in two synthetic runs (core and shared-shortcut, 2967 replicates pooled; bins pool scenarios with different site counts and sizes): at delta = 0.05 and level 10%, pass rate 0.055 for true AUROC below 0.55, 0.127 for 0.55 to 0.60, 0.591 for 0.60 to 0.65, 0.917 for 0.65 to 0.70; at level 5% the corresponding rates were 0.026, 0.062, 0.488, 0.884. Correction: the statement in DR-041 that the gate was too strict at N about 800 came from averaging replicates with very different true AUROC and is withdrawn; the gate behaves as a sensible test. Final level and delta are set from a curve computed at the real site counts.
- DR-046 DELEGATED. Interval diagnostics (shortcut set, P2): bias in D1 to D3 is small (at most 0.17 of the error SD); under-coverage of D3 at 20 sites reflects an underestimated standard error (ratio of implied standard error to the observed error spread 0.73 to 0.85 at 20 sites, 0.88 to 1.01 at 40 sites). Caveat adopted: with about 20 sites or fewer, D3 intervals are expected to under-cover; the cohort-informed simulation measures the shortfall at the real site counts and a variance inflation factor is adopted before the freeze if the shortfall is material. No untested interval construction is introduced.
- DR-047 DELEGATED. Cohort audit (implementation/audit): requirements R1 to R6 with thresholds fixed before any data were seen and committed in audit_config.json: at least 10 evaluable sites (at least 20 participants and at least 5 of each diagnosis each); at least 300 participants in evaluable sites; a split into 5 site groups each with at least 40 participants and at least 10 of each diagnosis; at least 90% of eligible participants with a baseline 3D T1 scan; at most 5% missing site identifier and at most 10% missing age or sex; PD fraction between 0.25 and 0.75 overall and at least 0.15 in each group. Output shared outside the investigator's environment is limited to PASS or FAIL per requirement and an overall GO or NO-GO. If the result is NO-GO, thresholds are not loosened after the fact: PPMI alone is declared infeasible for the pre-specified design and alternatives are weighed (DR-007). Download order: metadata tables first; images only after an overall GO.

- DR-048 STATED. The Head of Research and Innovation at the Open University of Kenya has approved the project and agreed to supervise it. The research remains independent in scientific direction (DR-043 stands).

- DR-049 DELEGATED. Staged retrieval of PPMI data: Stage A (metadata tables and the imaging search results list) first, into the git-ignored folder private/ppmi with owner-only permissions; Stage B (images) only after the cohort audit returns GO and free disk space is confirmed sufficient (currently 2.9 GB free on /mnt/c), in the smallest suitable format (NIfTI if offered). Bernard confirmed the laptop disk is secured (2026-12 session). Provenance recorded locally: data version label (Curated Data Cut v.2026-08-10, portal download 2026-12-06), download time, and SHA-256 checksums. No credentials or login links are stored in the repository.
