# PPMI Feasibility Assessment v0.1 (DRAFT, 2026-11-18)

Status key: PUBLIC-SECONDARY (from secondary sources, not PPMI documentation) | UNKNOWN (needs access) | PROPOSED.

## 1. What public sources suggest (PUBLIC-SECONDARY, to be verified against PPMI documentation)
- T1 protocol described as standardised 3D MP-RAGE/IR-FSPGR on 3T across about 50 international sites (arXiv 2508.10343, 2609.10890).
- Scanners span Siemens, Philips, GE and an anonymous vendor at 1.5 T and 3 T (Sci Rep 2021 leakage study); scanners are not sites.
- Published baseline cohorts depend on the filter: e.g. 406 baseline 3T Siemens MPRAGE (203 PD, 203 HC) in a 2020 study; counts in the PPMI MRI phenotypes paper (data to April 2024) cannot be mapped to our eligibility.
- Imaging access and publication rules: see ppmi governance notes in research-decisions.md; DUA text pending from Bernard.

## 2. What is UNKNOWN until access
Eligible PD and HC counts; sites with both diagnoses; diagnosis-by-site distribution; scanner/field-strength distribution per site; repeated scans; image quality failures; missing metadata;
whether clinical-site identifiers are available at the granularity needed for held-out-site folds; DAT-SPECT-confirmed status of PD labels and any diagnosis changes over follow-up.

## 3. Design requirements the cohort must satisfy (PROPOSED; numeric thresholds to be fixed by precision simulation in Document 3, before data inspection)
R1. Enough clinical sites with BOTH diagnoses to form held-out-site folds without any fold dominated by one site.
R2. Pooled held-out set large enough that error-ranking metrics have usable precision: the number of held-out ERRORS (not participants) drives precision; the expected error share at modest accuracy implies a
    required held-out size that must be derived by simulation including site clustering.
R3. Enough training participants after holding out sites to train a compact 3D CNN ensemble.
R4. Held-in evaluation participants (from training sites, excluded from training) in sufficient number for a same-ensemble contrast.
R5. Baseline T1 availability and acceptable quality for all counted participants.
R6. Balance: diagnosis proportions within held-out folds not so skewed that error-detection metrics degenerate.
Interim rule: if the audit shows too few eligible sites or too few held-out errors under any defensible fold design, PPMI alone is declared infeasible and the alternatives in section 5 are evaluated (decision for Bernard).

## 4. Cohort audit outputs required (exact tables; counts only, no participant-level data in chat or GitHub)
A1. Participants by diagnosis with baseline 3D T1 available.
A2. Exclusions at each step with reasons.
A3. Site-by-diagnosis table (counts), with sites ranked by size.
A4. Scanner manufacturer and field strength by site; sites with mixed scanners.
A5. Repeated-scan and missing-metadata counts.
A6. Candidate fold designs (group K-fold over sites) with per-fold participant counts by diagnosis.
A7. Age and sex balance by diagnosis and by site (descriptive).
A8. Site-shift magnitude: site-classification performance from images or features, on training-only data.
These tables are aggregate and shareable outside the investigator's own environment only if the DUA permits sharing derived counts (to be checked).

## 5. Alternatives or complements (UNVERIFIED leads)
- Leave-study-out using additional open PD cohorts (NEUROCON, Tao Wu named in arXiv 2407.17380): access terms, sizes, protocol comparability unknown.
- Multi-study PD databases like those used by Souza et al.: access unknown.
- A different disease with stronger signal: would change the clinical task; requires Bernard's decision and a new gap check.

## 6. Governance dependencies (BLOCKED on Bernard)
- Data Use Agreement text; eligibility of an independent researcher to apply; need for institutional ethics approval or exemption; permitted compute (local vs cloud) and use of AI-assisted tools;
  sharing of derived data, aggregate results and trained weights; manuscript notification and acknowledgement requirements (RRID:SCR_006431, retrieval date per public policy).

## 7. Computational feasibility (UNKNOWN: hardware not yet provided)
Needed from Bernard: GPU model and VRAM, system RAM, local storage, whether cloud compute is allowed under the DUA. Compact 3D CNN with 5 members on roughly 1 mm isotropic volumes is plausible
on a single modern GPU but depends on resolution and batch size; a measured estimate must wait for the audit and a small, Bernard-run timing test.

## 8. Current feasibility judgement
Not established. Public information makes a multi-site baseline T1 cohort plausible but does not show that site-by-diagnosis counts permit held-out-site evaluation. Proceed to protocol drafting with
PPMI as provisional dataset, with an explicit go/no-go at the cohort audit.
