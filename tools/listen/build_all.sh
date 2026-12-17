#!/usr/bin/env bash
# Builds the listening evidence (plan/PLAN.md S-LISTEN actions 1 to 6): phrases, ngspice references, candidate renders, the
# METRICS check, the blind pairs and SHEET.md, T-070 on the bundle, and the demos. Everything goes under build/listen/.
# Needs: ngspice 42, g++, python with numpy and scipy, and the published pd (PD_CLI, default "dotnet artifacts/pd/pd.dll").
# LISTEN_SEED is the pairs' seed: 1 in round 1, a new one in every later round (the skill's iterate procedure).
# The ngspice references are reused when build/listen/ref already holds all twelve (a rerun after a failure later in the script).
set -euo pipefail
cd "$(dirname "$0")/../.."

python -m pip install soundfile==0.14.0

B=build/listen
SEED="${LISTEN_SEED:-1}"
mkdir -p "$B"

python tools/listen/make_di.py --seed 20261210 --out "$B/di"

if [ "$(ls "$B/ref"/*.wav 2>/dev/null | wc -l)" -ne 12 ]; then
  python tools/listen/make_listen_refs.py --di "$B/di" --out "$B/ref" --jobs "${LISTEN_JOBS:-2}"
fi

rc=0
python tools/listen/make_listen_cands.py --di "$B/di" --ref "$B/ref" --out "$B/cand" --work "$B/work" --metrics "$B/METRICS.md" || rc=$?
if [ "$rc" -ne 0 ]; then
  echo "make_listen_cands.py exited $rc; METRICS.md follows (a stem above -80 dB halts at G-005)" >&2
  cat "$B/METRICS.md" >&2 || true
  exit "$rc"
fi

# DEV-017: the clips are 3 s long, not the skill's default 1 s. Over the first second of a phrase the clipper's candidate and reference
# agree to the 24-bit rounding of the clips (round 1: pair-10 -126 dB inside the clip, -106 dB over the stem), so T-070, which needs
# the reference side to fit its stem 6 dB better than the candidate's, cannot separate the sides there; a 3 s clip includes the loud
# passages where the error is. The pair fit at the default length is kept in PAIRS.md for the record, next to the written bundle's. PAIRS.md names the stem of each
# pair, so it goes to the key branch, not to the listener's (D-018); METRICS.md has no pair numbers.
rm -f "$B/PAIRS.md"
SECONDS_PER_CLIP=${LISTEN_CLIP_SECONDS:-3}
rm -rf "$B/bundle" "$B/bundle-try"
python tools/listen/make_blind_pairs.py --ref "$B/ref" --cand "$B/cand" --out "$B/bundle-try" --seed "$SEED" --fs 48000 --window start > /dev/null
{
  echo
  echo "## Pair fit with the skill's default clips (1 s, -23 dBFS rms; seed $SEED), for the record (DEV-017)"
  echo
  python tools/listen/pair_fit_report.py --bundle "$B/bundle-try" --sources "$B/ref" --cands "$B/cand"
} | tee -a "$B/PAIRS.md"
rm -rf "$B/bundle-try"
python tools/listen/make_blind_pairs.py --ref "$B/ref" --cand "$B/cand" --out "$B/bundle" --seed "$SEED" --fs 48000 --window start --seconds "$SECONDS_PER_CLIP"
{
  echo
  echo "## Pair fit of the written bundle ($SECONDS_PER_CLIP s clips, seed $SEED)"
  echo
  python tools/listen/pair_fit_report.py --bundle "$B/bundle" --sources "$B/ref" --cands "$B/cand"
} | tee -a "$B/PAIRS.md"
cat > "$B/bundle/SHEET.md" <<'SHEET'
# Listening sheet

Twelve pairs, `pair-01-A.wav` and `pair-01-B.wav` up to `pair-12`. In each pair one clip is a reference (a circuit simulator's
output) and the other is the plug-in's engine; both are scaled to the same loudness. Listen with headphones, as often as you
like, and write which side you think is the reference.

| pair | the reference is (A or B) |
|------|---------------------------|
| 01 | |
| 02 | |
| 03 | |
| 04 | |
| 05 | |
| 06 | |
| 07 | |
| 08 | |
| 09 | |
| 10 | |
| 11 | |
| 12 | |

Then the demos in `demos/`, and the questions in the gate record.
SHEET

LISTEN_BUNDLE="$PWD/$B/bundle" LISTEN_SOURCES="$PWD/$B/ref" LISTEN_CANDIDATES="$PWD/$B/cand" \
  python -m pytest tests/test_listen_bundle.py -p no:cacheprovider -q

python tools/listen/render_demos.py --di "$B/di" --events tools/listen/demos --out "$B/demos" --work "$B/work"

python tools/listen/hash_exports.py --markdown >> "$B/METRICS.md"

echo "listening evidence built in $B (pairs seed $SEED)"
