#!/usr/bin/env python3
"""The loudest clip level (rms, dBFS) at which every pair of the listening bundle keeps `--headroom` dB below full scale.

  python tools/listen/choose_pair_level.py --ref build/listen/ref --cand build/listen/cand [--cap -14] [--headroom 0.5]

Prints one integer (dB). Why: make_blind_pairs.py writes 24-bit clips at a common rms (default -23 dBFS). The 24-bit rounding of
a clip is a fixed noise floor, so relative to the clip it is -126 dB at -23 dBFS; tests/test_listen_bundle.py (T-070) asks the
reference-side clip to fit its stem 6 dB better than the candidate stem, and for stems that differ by about -120 dB inside the
clip the rounding floor leaves only 5.8 dB (round 1: pair-06). A louder clip lowers the floor in proportion and changes nothing
about the sound (DEV-017). The level is bounded by the crest of the most peaky clip.
"""
import argparse
import pathlib
import sys
import types

import numpy as np
import soundfile as sf

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import make_blind_pairs as M  # noqa: E402


def choose(ref, cand, cap=-14.0, headroom=0.5, window="start", seconds=1.0, fs=48000, fade=0.010):
    args = types.SimpleNamespace(seconds=seconds, window=window, rms_db=-23.0, fade=fade, fs=fs)
    stems = sorted({p.stem for p in pathlib.Path(ref).glob("*.wav")} & {p.stem for p in pathlib.Path(cand).glob("*.wav")})
    worst = -np.inf
    for stem in stems:
        for d in (ref, cand):
            seg = M.prepare(*sf.read(pathlib.Path(d) / f"{stem}.wav"), args)
            worst = max(worst, 20 * np.log10(np.max(np.abs(seg))))
    level = -23.0 + (-headroom - worst)
    return int(max(np.floor(min(level, cap)), -23))  # never quieter than the skill's default


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--ref", required=True)
    ap.add_argument("--cand", required=True)
    ap.add_argument("--cap", type=float, default=-14.0)
    ap.add_argument("--headroom", type=float, default=0.5)
    a = ap.parse_args(argv)
    print(choose(a.ref, a.cand, a.cap, a.headroom))
    return 0


if __name__ == "__main__":
    sys.exit(main())
