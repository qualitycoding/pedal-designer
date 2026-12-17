#!/usr/bin/env python3
"""ngspice references for the listening test (plan/PLAN.md S-LISTEN action 2): the method of tests/fixtures/make_refs.py
(spike SP02: PWL source with a point at every input sample = the linear interpolation of SpiceForge's LinearOversampler;
the node voltage is taken at the engine's step times and averaged per output sample as LinearOversampler.Downsample does;
F = 8; the diode model copies the schematic's IS and n; TEMP = TNOM = 21.0246 degC so ngspice's kT/q is LiveSPICE's 25.35 mV),
run on each DI phrase for the clipper and the rc2 circuits.

  python tools/listen/make_listen_refs.py --di build/listen/di --out build/listen/ref [--jobs 2]

Writes <circuit>-<phrase>.wav (24-bit, 48 kHz) for 2 circuits x 6 phrases = 12 files. Needs ngspice 42 on PATH.

One difference from make_refs.py, recorded as DEV-014: that script asks ngspice for output at a quarter of the engine's step
(1/(4 F fs)) and interpolates; here ngspice's output step is 1/(F fs), which is exactly the instants that are needed
((k - 1 + (j + 1)/F)/fs), so the file is a quarter the size. The solver's own time step is still limited to
1/(4 F fs) (the fourth argument of .tran), as there, so the solution is the same.
"""
import argparse
import concurrent.futures
import pathlib
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf

FS = 48000
F = 8
CIRCUITS = {
    "clipper": ("R1 in a 100\nD1 a b DM\nD2 b a DM\nR2 b 0 100\n.model DM D (IS=1p N=1)\n", "a"),
    "rc2": ("R1 in n1 100\nC1 n1 0 10u\nR2 n1 out 100\nC2 out 0 10u\n", "out"),
}


def reference(name, body, node, x, work):
    n = len(x)
    dur = n / FS
    pts = " ".join(f"{k / FS:.12g} {v:.17g}" for k, v in enumerate(x))
    out_step = 1 / (FS * F)
    max_step = 1 / (FS * F * 4)
    deck = (f"* {name}\nV1 in 0 PWL({pts})\n{body}"
            ".options temp=21.0246 tnom=21.0246 method=trap reltol=1e-8 abstol=1e-15 vntol=1e-11 gmin=1e-18\n"
            f".tran {out_step:.12g} {dur:.12g} 0 {max_step:.12g}\n.control\nrun\nwrdata {name}_raw.txt v({node})\nquit\n.endc\n.end\n")
    (work / f"{name}.cir").write_text(deck)
    r = subprocess.run(["ngspice", "-b", f"{name}.cir"], cwd=work, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"ngspice failed for {name} (exit {r.returncode}): {r.stdout[-400:]} {r.stderr[-400:]}")
    d = np.loadtxt(work / f"{name}_raw.txt")
    if d.ndim != 2 or d.shape[0] < n * F:
        sys.exit(f"ngspice output for {name} has {d.shape} rows, expected at least {n * F}")
    ts = np.array([(k - 1 + (j + 1) / F) / FS for k in range(n) for j in range(F)])
    v = np.interp(ts, d[:, 0], d[:, 1]).reshape(n, F).mean(axis=1)
    v[0] = 0.0  # sample 0's steps lie before t = 0
    return v


def one(job):
    circuit, phrase, di_path, out_path = job
    body, node = CIRCUITS[circuit]
    x = np.fromfile(di_path, dtype="<f8")
    with tempfile.TemporaryDirectory() as tmp:
        v = reference(f"{circuit}_{phrase}", body, node, x, pathlib.Path(tmp))
    if not np.all(np.isfinite(v)) or np.sqrt(np.mean(v ** 2)) < 1e-4:
        sys.exit(f"reference {circuit}-{phrase} is not finite or is silent")
    if np.max(np.abs(v)) >= 1.0:
        sys.exit(f"reference {circuit}-{phrase} reaches full scale")
    sf.write(out_path, v, FS, subtype="PCM_24")
    return f"{circuit}-{phrase}: rms {np.sqrt(np.mean(v ** 2)):.5f}, peak {np.max(np.abs(v)):.4f}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--di", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--only", help="comma-separated stems to make (a test aid)")
    a = ap.parse_args(argv)
    di, out = pathlib.Path(a.di), pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    phrases = sorted(p.stem for p in di.glob("*.f64"))
    if not phrases:
        sys.exit(f"no .f64 phrases in {di}")
    jobs = [(c, p, str(di / f"{p}.f64"), str(out / f"{c}-{p}.wav")) for c in CIRCUITS for p in phrases]
    if a.only:
        wanted = set(a.only.split(","))
        jobs = [j for j in jobs if f"{j[0]}-{j[1]}" in wanted]
    with concurrent.futures.ProcessPoolExecutor(max_workers=a.jobs) as pool:
        for line in pool.map(one, jobs):
            print(line, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
