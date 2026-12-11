#!/usr/bin/env bash
# Record SpiceForge's own `dynamic` validation as a baseline (S-002 step 12a; a measurement, not a check).
# Writes artifacts/validate-baseline.log (the output, then the exit code and duration) and prints notices.
# Exits 0 only after the log is written, 1 if it could not be written.
set -euo pipefail
mkdir -p artifacts
out=artifacts/validate-baseline.out
start=$(date +%s)
rc=0
dotnet run -c Release --project SpiceForge.Validate -- dynamic > "$out" 2>&1 || rc=$?
end=$(date +%s)
duration=$((end - start))
{
  cat "$out"
  echo "--- exit code: $rc"
  echo "--- duration seconds: $duration"
} > artifacts/validate-baseline.log
if ! test -s artifacts/validate-baseline.log; then
  echo "validate-baseline log was not written" >&2
  exit 1
fi
cases=$(python scripts/validate_cases.py "$out" | tr '\n' ',' | sed 's/,$//')
echo "::notice title=validate-baseline::sha=${GITHUB_SHA:-unknown} exit=$rc duration_s=$duration"
# Failing case names, split so that no notice exceeds 1000 characters.
python - "$cases" <<'PY'
import sys
names = [n for n in sys.argv[1].split(",") if n]
sha = __import__("os").environ.get("GITHUB_SHA", "unknown")
cur, part = f"sha={sha} failing:", 1
for n in names:
    if len(cur) + 1 + len(n) > 1000:
        print(f"::notice title=validate-baseline cases part {part}::{cur}")
        cur, part = f"sha={sha} failing:", part + 1
    cur += " " + n
print(f"::notice title=validate-baseline cases part {part}::{cur}")
PY
exit 0
