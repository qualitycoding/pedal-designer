#!/usr/bin/env python3
"""Six 4 s mono 48 kHz guitar DI phrases from a Karplus-Strong model (plan/PLAN.md S-LISTEN action 1).

  python tools/listen/make_di.py --seed 20261210 --out build/listen/di

Writes <phrase>.f64 (raw little-endian float64, the input of the engine renderer and of the ngspice references) and
<phrase>.wav (24-bit) for each phrase, peak 0.5. The phrases are made here from a synthetic model, so they carry no
copyright of anyone else. The same seed gives the same bytes.
"""
import argparse
import pathlib
import sys

import numpy as np
import soundfile as sf

FS = 48000
SECONDS = 4.0
PEAK = 0.5


def pluck(freq, seconds, rng, damping=0.996, brightness=0.5, fs=FS):
    """One string: a Karplus-Strong delay line (the loop is a two-point average, which damps the highs), excited by a
    noise burst low-passed by `brightness` (0 = dull, 1 = white). Whole-sample delay, so the pitch is within about 10 cents
    above 300 Hz; a DI test signal needs no more."""
    n = int(round(seconds * fs))
    period = max(2, int(round(fs / freq)))
    burst = rng.uniform(-1.0, 1.0, period)
    for i in range(1, period):  # one-pole low-pass of the excitation
        burst[i] = brightness * burst[i] + (1.0 - brightness) * burst[i - 1]
    burst -= burst.mean()
    y = np.zeros(n + 2 * period)
    y[:period] = burst
    # block by block: y[k] = damping * 0.5 * (y[k - period] + y[k - period - 1])
    start = period
    while start < n:
        stop = min(start + period, n)
        prev = y[start - period:stop - period]
        prev1 = y[start - period - 1:stop - period - 1] if start - period - 1 >= 0 else np.concatenate(([0.0], y[start - period:stop - period - 1]))
        y[start:stop] = damping * 0.5 * (prev + prev1)
        start = stop
    return y[:n]


def place(track, note, start_seconds, fs=FS):
    i = int(round(start_seconds * fs))
    if i >= len(track):
        return
    seg = note[:len(track) - i]
    track[i:i + len(seg)] += seg


def hz(name):
    """'E2' -> 82.41 Hz (equal temperament, A4 = 440)."""
    semis = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    letter, rest = name[0], name[1:]
    shift = 0
    if rest and rest[0] == "#":
        shift, rest = 1, rest[1:]
    octave = int(rest)
    return 440.0 * 2 ** ((semis[letter] + shift + 12 * (octave - 4) - 9) / 12)


def lowe_chug(rng):
    t = np.zeros(int(SECONDS * FS))
    for k in range(16):  # eighth notes at 120 bpm, a short note each (palm-style gate on the tail)
        note = pluck(hz("E2"), 0.22, rng, damping=0.990, brightness=0.35)
        note *= np.exp(-np.arange(len(note)) / (0.09 * FS))
        place(t, note, 0.25 * k)
    return t


def open_chord(rng):
    t = np.zeros(int(SECONDS * FS))
    for k, name in enumerate(["E2", "B2", "E3", "G#3", "B3", "E4"]):  # an open E major strummed down
        place(t, pluck(hz(name), SECONDS, rng, damping=0.9985, brightness=0.55), 0.012 * k)
    return t


def melody(rng):
    t = np.zeros(int(SECONDS * FS))
    notes = ["E4", "G#4", "B4", "A4", "G#4", "F#4", "E4", "G#4"]
    for k, name in enumerate(notes):  # eight notes of half a second
        place(t, pluck(hz(name), 0.9, rng, damping=0.998, brightness=0.6), 0.5 * k)
    return t


def palm_riff(rng):
    t = np.zeros(int(SECONDS * FS))
    riff = [("E2", 0.0), ("E2", 0.25), ("G2", 0.5), ("E2", 0.75), ("A2", 1.0), ("E2", 1.25), ("G2", 1.5), ("B2", 1.75)]
    for bar in range(2):
        for name, at in riff:
            note = pluck(hz(name), 0.2, rng, damping=0.985, brightness=0.3)
            note *= np.exp(-np.arange(len(note)) / (0.06 * FS))
            place(t, note, at + 2.0 * bar)
    return t


def arpeggio(rng):
    t = np.zeros(int(SECONDS * FS))
    for k, name in enumerate(["A2", "E3", "A3", "C4", "E4", "C4", "A3", "E3"]):  # slow A minor, half a second each
        place(t, pluck(hz(name), 1.6, rng, damping=0.9992, brightness=0.5), 0.5 * k)
    return t


def lead(rng):
    t = np.zeros(int(SECONDS * FS))
    line = [("B4", 0.0, 0.5), ("E5", 0.5, 0.5), ("F#5", 1.0, 0.25), ("G#5", 1.25, 0.25), ("B5", 1.5, 1.0), ("A5", 2.5, 0.5), ("G#5", 3.0, 0.25), ("F#5", 3.25, 0.25), ("E5", 3.5, 0.5)]
    for name, at, dur in line:
        note = pluck(hz(name), dur + 0.4, rng, damping=0.9993, brightness=0.7)
        note *= np.minimum(1.0, np.maximum(0.0, (dur + 0.4 - np.arange(len(note)) / FS) / 0.4))  # a release after the held length
        place(t, note, at)
    return t


PHRASES = {
    "low-e-chug": lowe_chug,
    "open-chord": open_chord,
    "melody": melody,
    "palm-riff": palm_riff,
    "arpeggio": arpeggio,
    "lead": lead,
}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for i, (name, make) in enumerate(PHRASES.items()):
        rng = np.random.default_rng([a.seed, i])
        x = make(rng)
        if not np.all(np.isfinite(x)) or np.max(np.abs(x)) < 1e-3:
            sys.exit(f"phrase {name} is silent or not finite")
        # Every phrase starts from exact silence with a 5 ms raised-cosine fade-in. The ngspice references begin at the DC
        # operating point of the source's first value, the exported engine at its export-time DC state (input 0): a phrase whose
        # first sample is not 0 gives the two a different charge on a capacitor (rc2 then differed by -27 to -52 dB; lesson
        # L-20261217T010000Z).
        ramp = int(0.005 * FS)
        x[:ramp] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(ramp) / ramp)
        x = x * (PEAK / np.max(np.abs(x)))
        x.astype("<f8").tofile(out / f"{name}.f64")
        sf.write(out / f"{name}.wav", x, FS, subtype="PCM_24")
        print(f"wrote {name}: {len(x)} samples, peak {np.max(np.abs(x)):.3f}, rms {np.sqrt(np.mean(x ** 2)):.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
