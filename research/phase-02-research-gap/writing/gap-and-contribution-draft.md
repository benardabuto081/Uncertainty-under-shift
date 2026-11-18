# Research Gap and Contribution (DRAFT v0.1, 2026-11-18)

Gap. Prior work shows that site information is encoded in Parkinson's disease T1 MRI, that unseen-site classification is fragile, and that ensemble uncertainty can support selective prediction
in other imaging tasks. Within a documented but non-exhaustive search, we found no study that combines these elements by evaluating, for the same trained ensembles, how well uncertainty scores
rank errors and support abstention on held-in versus held-out sites in Parkinson's disease T1 MRI classification.

Contribution. We provide an empirical evaluation with: (i) a pre-specified feasibility gate on held-out-site signal; (ii) same-ensemble held-in and held-out comparison; (iii) error-rate-aware
outcomes; (iv) a comparison of mutual information with predictive entropy and maximum softmax confidence; (v) an estimate of the share of errors that are confident with low disagreement;
(vi) site-clustered inference. We do not claim a new method, a new shortcut, or a causal mechanism. Results, whether positive, null or negative, will be reported in full.
