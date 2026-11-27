#!/usr/bin/env bash
# Blocks a push if tracked files could expose restricted data, model weights or credentials.
# Install once from the repository root:  ln -sf ../../scripts/pre-push-check.sh .git/hooks/pre-push
status=0
bad_ext='\.(nii|nii\.gz|dcm|mgz|mgh|pt|pth|ckpt|safetensors|h5|npz|npy|pkl|pickle|joblib|onnx)$'
if git ls-files | grep -Ei "$bad_ext" > /dev/null; then
  echo "BLOCKED: tracked files with restricted-data or model-weight extensions:"
  git ls-files | grep -Ei "$bad_ext"
  status=1
fi
table_pat='(participant|subject|patient|metadata|demographic).*\.(csv|tsv|xlsx?)$'
if git ls-files | grep -Ei "$table_pat" > /dev/null; then
  echo "BLOCKED: tracked files that look like participant-level tables:"
  git ls-files | grep -Ei "$table_pat"
  status=1
fi
cred_pat='CreatePassword|BEGIN (RSA|OPENSSH|EC) PRIVATE KEY|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|(password|passwd|secret|api[_-]?key|token)[[:space:]]*[:=][[:space:]]*[^[:space:]]{6,}'
hits=$(git grep -nEI "$cred_pat" -- . ':!scripts/pre-push-check.sh' ':!documentation/working-practice.md' | head -n 5)
if [ -n "$hits" ]; then
  echo "BLOCKED: credential-like text found:"
  echo "$hits"
  status=1
fi
if [ "$status" = 0 ]; then echo "pre-push check passed"; fi
exit $status
