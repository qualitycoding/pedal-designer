#!/usr/bin/env bash
# SpiceForge's own `dynamic` validation as a blocking check (S-006; AA-30, PM6-03).
# Fails (exit 1) only on a failing circuit that is not listed in ci/validate_baseline.txt, and when the output holds no
# circuit at all. Circuits that fail at the baseline (the S-002 measurement) are reported but do not fail the step.
# Usage: scripts/validate_check.sh [--baseline <file>] [-- <extra Validate arguments>]
set -euo pipefail
baseline=ci/validate_baseline.txt
if [ "${1:-}" = "--baseline" ]; then baseline="$2"; shift 2; fi
if [ "${1:-}" = "--" ]; then shift; fi
mkdir -p artifacts
out=artifacts/validate-check.out
rc=0
dotnet run -c Release --project SpiceForge.Validate -- dynamic --jobs auto "$@" > "$out" 2>&1 || rc=$?
cp "$out" artifacts/validate-check.log
echo "--- exit code: $rc" >> artifacts/validate-check.log
python scripts/validate_cases.py "$out" | sort -u > artifacts/validate-failing.txt
if ! grep -q '^=== ' "$out"; then
  echo "::error title=validate-check::the output holds no circuit; Validate did not run (exit $rc)"
  python scripts/annotate_tail.py "$out" "validate-check output" 20 || true
  exit 1
fi
sed -e 's/[[:space:]]*$//' -e '/^$/d' "$baseline" | sort -u > artifacts/validate-baseline-names.txt
new=$(comm -23 artifacts/validate-failing.txt artifacts/validate-baseline-names.txt)
known=$(comm -12 artifacts/validate-failing.txt artifacts/validate-baseline-names.txt | tr '\n' ',' | sed 's/,$//')
total=$(grep -c '^=== ' "$out")
if [ -n "$new" ]; then
  while IFS= read -r name; do
    echo "::error title=validate-check::failing circuit not in ci/validate_baseline.txt: $name"
  done <<< "$new"
  exit 1
fi
echo "::notice title=validate-check::sha=${GITHUB_SHA:-unknown} circuits=$total exit=$rc failing only at the baseline: ${known:-none}"
exit 0
