# Project Status

Last updated: 2026-11-19

## Current phase
Phase 3: Experimental Research Protocol. Part 1 v0.2 and Part 2 v0.2 approved 2026-11-19 (not frozen). Phase 3 writing sections drafted.

## Current milestone
Stage S-I simulation on synthetic data. Built and tested: generator, design with leakage tests, scores, metrics, learner, pipeline, estimands D1-D3, interval procedures P1-P3 and whole-site variants P1b-P2b, feasibility gate, truth computation, run driver, summaries, H2 endpoint study. Running: extended core pass (100 replicates per scenario) and the endpoint study. Next: read results against the section 8 criteria, extend to 1000 replicates, then cohort audit and Stage S-II once PPMI access exists.

## Decisions (see research/decisions/research-decisions.md)
Approved: DR-001 to DR-003, DR-005, DR-006, DR-009, DR-010 (instruction), DR-011 to DR-019, DR-021.
Adopted under delegated authority, reversible before the freeze: DR-020, DR-022 to DR-026.
Proposed, not approved: contents of the PPMI Data Governance and Publication Addendum.
Unresolved: DR-004, DR-007, ensemble size and architecture, value of R, all [SIM] parameters, final interval procedure and H2 operating point.

## Outstanding
- PPMI application submitted 2026-11-19; committee decision pending. Written PPMI answers needed on aggregate outputs and AI tools, cloud compute, and weights.
- Institutional or ethics determination (gate G-C); storage plan (about 15 GB free on the Windows drive).
- Full texts of three closest competitors; publication status of one cited study.

## Known risks
- Weak held-out-site signal; few sites; inference with about 10 sites looks fragile in early synthetic runs; selective-prediction contrast imprecise at small sample sizes; CPU-only laptop with cloud use unconfirmed.

## Next milestone
Synthetic results review and extension; compute benchmark on synthetic tensors; cohort audit specification. No data download or model implementation on real data.
