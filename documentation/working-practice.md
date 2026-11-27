# Working Practice

## Commit and push routine
Commit after each meaningful unit of work (a tested code change, a protocol or decision-register update, a written section). Push at the end of each working session and after each milestone. Commit messages state what changed and why.

## Never commit or push
Participant-level data or images; any file derived from participant-level data that could identify or reconstruct participants (predictions, features, arrays, scores per participant); trained model weights and checkpoints; account passwords, tokens, login links or keys.
The data-protection rules in .gitignore and the pre-push check (scripts/pre-push-check.sh, installed as a git hook) enforce this; the check is a safety net, not a substitute for care.

## Visibility
The repository is private until a release review before submission. Public release covers code, configurations, documentation and aggregate results permitted by the PPMI agreement. Trained weights are not released publicly (they may only be shared through methods approved by the data provider).

## Synthetic results
Raw simulation files (large CSV and log files) stay local; verdict text, configuration records and summary tables may be committed.
