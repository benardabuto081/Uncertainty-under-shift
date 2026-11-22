# Phase 3 Summary (DRAFT v0.1, 2026-11-19)

## What was investigated and why
How to turn the validated research question into an executable, pre-specified evaluation, and whether the planned design can be assessed in synthetic data before any restricted data are used.

## Sources and methods
Document 3 Part 1 (design, estimands, inference framework, feasibility gate, simulation plan, freeze procedure) and Part 2 (preprocessing and shortcut audit, models and ensembles, compute plan, reproducibility, governance), both approved on 2026-11-19; the PPMI Data Use Agreement text; a governance addendum (proposed). A synthetic simulation infrastructure was built with automated tests: data generator with site structure and an optional site-correlated shortcut; the evaluation design with single-assignment cross-fitting and leakage tests; scores, metrics and pooling rules checked on hand-computed cases; an ensemble learner; the outer-fold pipeline; estimands D1 to D3; candidate interval procedures; the feasibility gate; conditional truth computation; a resumable run driver; summary tables.

## Findings so far
None from real data. In early synthetic runs, intervals from procedures that resample sites and then participants were wider than needed (hypothesis: within-site variability counted twice), prompting whole-site variants; selective-prediction contrasts at a fixed coverage were imprecise at small sample sizes, prompting a study of alternative operating points. These are preliminary observations from partial synthetic runs, not results.

## Decisions
Approved: DR-001 to DR-003, DR-005, DR-006 with addendum, DR-009, DR-010 (instruction), DR-011 to DR-019, DR-021. Adopted under delegated authority and reversible before the freeze: DR-020, DR-022 to DR-026. See research/decisions/research-decisions.md.

## Limitations
Simulation truths are conditional on fitted simulation ensembles and on a generative model that cannot represent real MRI; coverage and error rates apply to that model until the cohort-informed stage; the gate threshold and the interval procedure are not yet fixed.

## Unresolved
PPMI decision and eligibility; ethics determination; permitted compute; storage plan; cohort and site counts; ensemble size and architecture; value of R; K, minimum site size, delta, equivalence margins; final interval procedure; final H2 operating point.

## Implications for the next phase
Complete the synthetic pass (extended core run, endpoint study, extension), then the metadata-only cohort audit and cohort-informed simulation after access, the preprocessing and compute benchmarks, the gate, and the protocol freeze, before any outer-fold evaluation.
