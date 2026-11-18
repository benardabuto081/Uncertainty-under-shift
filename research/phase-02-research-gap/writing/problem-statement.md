# Problem Statement (DRAFT v0.1, 2026-11-18)

A classifier deployed at a new imaging site meets data whose acquisition characteristics differ from those it was trained on. An abstention policy based on predictive uncertainty is
safe only if the uncertainty score ranks the model's errors above its correct predictions at that new site. Two things can undermine this. First, errors under shift may be systematic
rather than random: if ensemble members share biases from the same training data, they can agree on the same wrong answer with high confidence, giving low disagreement exactly where
the error occurs. Second, the error rate and class balance themselves change under shift, so a drop in a raw error-detection metric cannot be attributed to the quality of the uncertainty score.
In Parkinson's disease T1 MRI classification, where site information is present in the images and held-out-site discrimination is modest, it is not known how well ensemble uncertainty ranks errors for unseen sites, how much abstention reduces risk, or how often errors are confident with low disagreement.
