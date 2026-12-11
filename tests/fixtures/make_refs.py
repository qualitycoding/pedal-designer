# FROZEN — DO NOT MODIFY (plan/PLAN.md, HANDOFF.md "The frozen suite")
"""Generates the ngspice references for the engine-accuracy tests (T-010, T-011, T-023) from spike SP02's method.
Run from this directory with ngspice 42 on PATH: python make_refs.py. Writes refs/input_48k.f64 and
refs/<circuit>_ref_48k.f64 (raw little-endian float64, 48 kHz, one channel).

Input: 82.41 Hz plus harmonics 2 to 5 at amplitudes 1/k, normalised to peak 1, scaled to 0.5 for the first 0.125 s
and 1.0 for the next 0.125 s. ngspice is driven through a PWL source with a point at every input sample, which is the
linear interpolation SpiceForge's LinearOversampler applies between samples; the node voltage is sampled at the
engine's step times (n-1+(j+1)/F)/fs, j = 0..F-1, and averaged per output sample, as LinearOversampler.Downsample does.
F = 8. The diode model copies the schematic's IS and n; TEMP = TNOM = 21.0246 degC (kT/q with ngspice's constants 1.38064852e-23 and 1.6021766208e-19) makes ngspice's kT/q equal
LiveSPICE's VT of 25.35 mV. Netlists follow the schematics' wiring as traced in research/claims.json C-016."""
import math, subprocess, sys, pathlib
import numpy as np
FS, F, DUR = 48000, 8, 0.25
EXTRA_RATES = (44100, 96000)   # rc2 references at other host rates (T-029; pre-mortem PM2-04)
CIRCUITS = {
    'clipper': ("R1 in a 100\nD1 a b DM\nD2 b a DM\nR2 b 0 100\n.model DM D (IS=1p N=1)\n", 'a'),
    'rc2': ("R1 in n1 100\nC1 n1 0 10u\nR2 n1 out 100\nC2 out 0 10u\n", 'out'),
}
def test_input(fs=None):
    fs = fs or FS
    n = int(fs * DUR)
    t = np.arange(n) / fs
    sig = sum(np.sin(2 * np.pi * 82.41 * k * t) / k for k in range(1, 6))
    sig /= np.max(np.abs(sig))
    return np.where(t < DUR / 2, 0.5, 1.0) * sig
def reference(name, body, node, x, work, fs=None):
    fs = fs or FS
    n = len(x)
    pts = ' '.join(f'{k / fs:.12g} {v:.17g}' for k, v in enumerate(x))
    step = 1 / (fs * F * 4)
    deck = (f"* {name}\nV1 in 0 PWL({pts})\n{body}"
            ".options temp=21.0246 tnom=21.0246 method=trap reltol=1e-8 abstol=1e-15 vntol=1e-11 gmin=1e-18\n"
            f".tran {step:.12g} {DUR:.12g} 0 {step:.12g}\n.control\nrun\nwrdata {name}_raw.txt v({node})\nquit\n.endc\n.end\n")
    (work / f'{name}.cir').write_text(deck)
    r = subprocess.run(['ngspice', '-b', f'{name}.cir'], cwd=work, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f'ngspice failed for {name} (exit {r.returncode}): {r.stdout[-400:]} {r.stderr[-400:]}')
    d = np.loadtxt(work / f'{name}_raw.txt')
    if d.ndim != 2 or d.shape[0] < n * F:
        sys.exit(f'ngspice output for {name} has {d.shape} rows, expected at least {n * F}')
    ts = np.array([(k - 1 + (j + 1) / F) / fs for k in range(n) for j in range(F)])
    v = np.interp(ts, d[:, 0], d[:, 1]).reshape(n, F).mean(axis=1)
    v[0] = 0.0  # sample 0's steps lie before t = 0; the tests skip the first 480 samples
    return v
def main():
    out = pathlib.Path('refs'); out.mkdir(exist_ok=True)
    work = pathlib.Path('refs_work'); work.mkdir(exist_ok=True)
    x = test_input()
    x.astype('<f8').tofile(out / 'input_48k.f64')
    for name, (body, node) in CIRCUITS.items():
        v = reference(name, body, node, x, work)
        if not np.all(np.isfinite(v)) or np.sqrt(np.mean(v ** 2)) < 1e-3:
            sys.exit(f'reference {name} is not finite or is silent')
        v.astype('<f8').tofile(out / f'{name}_ref_48k.f64')
        print(f'wrote refs/{name}_ref_48k.f64 ({len(v)} samples, rms {np.sqrt(np.mean(v ** 2)):.6f})')
    for fs in EXTRA_RATES:
        xr = test_input(fs)
        body, node = CIRCUITS['rc2']
        v = reference(f'rc2_{fs}', body, node, xr, work, fs)
        if not np.all(np.isfinite(v)) or np.sqrt(np.mean(v ** 2)) < 1e-3:
            sys.exit(f'reference rc2 at {fs} is not finite or is silent')
        v.astype('<f8').tofile(out / f'rc2_ref_{fs // 1000}k.f64')
        print(f'wrote refs/rc2_ref_{fs // 1000}k.f64 ({len(v)} samples)')
main()
