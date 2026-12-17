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

# DEV-017: the clips are written at the loudest rms that keeps every clip 0.5 dB below full scale (at most -14 dBFS), not at the skill's
# default -23 dBFS: the 24-bit rounding floor of a clip is fixed, so relative to the clip it falls as the level rises, and at -23 dBFS
# (-126 dB) T-070 had only 5.8 dB of margin for a pair whose sides differ by -121 dB inside the clip (round 1, pair-06). The pair fit
# is reported at every integer level from the default up to the chosen one, for the record and for diagnosis (METRICS.md).
rm -rf "$B/bundle" "$B/bundle-try"
LEVEL=$(python tools/listen/choose_pair_level.py --ref "$B/ref" --cand "$B/cand" --headroom 0.5)
echo "clip level $LEVEL dBFS rms"
for L in $(seq -23 "$LEVEL"); do
  python tools/listen/make_blind_pairs.py --ref "$B/ref" --cand "$B/cand" --out "$B/bundle-try" --seed "$SEED" --fs 48000 --window start --rms-db "$L" > /dev/null
  {
    echo
    echo "## Pair fit at a clip level of $L dBFS rms (seed $SEED)"
    echo
    python tools/listen/pair_fit_report.py --bundle "$B/bundle-try" --sources "$B/ref" --cands "$B/cand"
  } | tee -a "$B/METRICS.md"
  rm -rf "$B/bundle-try"
done
python tools/listen/make_blind_pairs.py --ref "$B/ref" --cand "$B/cand" --out "$B/bundle" --seed "$SEED" --fs 48000 --window start --rms-db "$LEVEL"
echo "- written clip level: $LEVEL dBFS rms" >> "$B/METRICS.md"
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
