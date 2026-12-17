#!/usr/bin/env python3
"""Predicts, without ngspice or the engine, how far a BDF2 solution at the export's 8x step (D-003) is from the exact response of
the rc2 circuit (R1 = R2 = 100 ohm, C1 = C2 = 10 uF) for a listening phrase, with the engine's input operator (linear
interpolation between samples, steps averaged per sample). Used to diagnose the S-LISTEN rc2-lead stem above -80 dB
(GATE-G-005-r1.md): the prediction is the discretisation error of the method, not a defect of the engine or of the reference.

  python tools/listen/bdf2_model.py build/listen/di/lead.f64 [...]

Prints, per phrase, the rms of the exact response and the BDF2 error against it in dB (first 480 samples skipped, as in the
frozen accuracy tests)."""
import sys

import numpy as np
import scipy.signal as ss

FS, F = 48000, 8
R, C = 100.0, 10e-6
A = np.array([[-2.0, 1.0], [1.0, -1.0]]) / (R * C)
B = np.array([1.0, 0.0]) / (R * C)
H = 1 / (FS * F)


def per_sample(y, n, offset):
    tt = np.array([(k - 1 + (j + 1) / F) / FS for k in range(n) for j in range(F)])
    idx = np.rint(tt / (H / offset)).astype(int) + F * offset
    v = y[np.clip(idx, 0, len(y) - 1)].reshape(n, F).mean(axis=1)
    v[0] = 0.0
    return v


def exact(x):
    """First-order-hold discretisation at a quarter of the engine's step: exact for the piecewise-linear input."""
    n, sub = len(x), 4
    t = np.arange(-F * sub, n * F * sub + 1) * (H / sub)
    u = np.where(t < 0, 0.0, np.interp(t, np.arange(n) / FS, x))
    ad, bd, cd, dd, _ = ss.cont2discrete((A, B[:, None], np.array([[0.0, 1.0]]), np.zeros((1, 1))), H / sub, method="foh")
    num, den = ss.ss2tf(ad, bd, cd, dd)
    return per_sample(ss.lfilter(num[0], den, u), n, sub)


def bdf2(x):
    n = len(x)
    m = np.linalg.inv(1.5 / H * np.eye(2) - A)
    u = np.interp(np.arange(-F, n * F) * H, np.arange(n) / FS, x)
    u[:F] = 0.0
    y = np.zeros(n * F + F)
    x1 = np.zeros(2)
    x2 = np.zeros(2)
    for i in range(len(y)):
        xn = m @ ((4 * x1 - x2) / (2 * H) + B * u[i])
        y[i] = xn[1]
        x2, x1 = x1, xn
    return per_sample(y, n, 1)


def main(paths):
    for p in paths:
        x = np.fromfile(p, dtype="<f8")
        ex, bd = exact(x), bdf2(x)
        rms = np.sqrt(np.mean(ex[480:] ** 2))
        err = 20 * np.log10(np.sqrt(np.mean((bd[480:] - ex[480:]) ** 2)) / rms)
        print(f"{p}: exact rms {rms:.5f}, BDF2 at 8x vs exact {err:.1f} dB")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
