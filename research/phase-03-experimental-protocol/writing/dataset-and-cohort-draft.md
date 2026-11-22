# Dataset and Cohort Draft (DRAFT v0.1, 2026-11-19)

Describes the planned dataset and cohort. No cohort statistics are available yet, because data access has not been granted. Bracketed items are to be completed from the cohort audit; nothing in brackets is an estimate.

## Data source
The Parkinson's Precision Medicine Initiative (PPMI) is an observational, multi-site study whose imaging includes structural MRI. Public descriptions of its protocol report a standardised 3D T1-weighted acquisition across many international sites and a mixture of scanner vendors and field strengths; these descriptions come from secondary sources and are to be verified against PPMI documentation [verified protocol description and acquisition parameters]. Access follows the PPMI application and Data Use Agreement [date of approval; data-cut date; version].

## Eligibility
Included: participants enrolled as PD or healthy control with a baseline 3D T1-weighted scan passing acquisition and quality criteria [criteria]. Excluded: other cohort categories, missing site identifier, failed preprocessing or quality control, duplicate records, and participants whose enrolment diagnosis was later changed under a rule fixed at audit [rule]. Each exclusion is counted with its reason.

## Sites
A site is a PPMI clinical site identifier. Sensitivity analyses use site-by-scanner combinations. [Number of sites; number with both diagnoses; size distribution; sites below the minimum size and their handling.]

## Participant characteristics
[Participants by diagnosis; age and sex by diagnosis and by site; scanner manufacturer and field strength by site; repeated scans; missing metadata; diagnosis-by-site table.] These tables are descriptive and contain aggregate counts only.

## Feasibility for held-out-site evaluation
Requirements fixed in advance: enough sites with both diagnoses to form balanced site groups; enough held-out errors for usable precision of error-ranking metrics, as determined by the cohort-informed simulation; enough training participants after withholding sites; adequate baseline scan quality. [Audit result against each requirement; go or no-go decision recorded in the decision register.]

## Limitations to state
Single study and cohort; protocol standardisation may make site-related shift smaller than in routine clinical data; early-stage PD may be hard to classify from structural MRI; diagnosis labels follow the study's cohort assignment; data are not locked and may change between data cuts.
