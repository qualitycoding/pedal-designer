"""Shared helpers of the listening scripts (plan/PLAN.md S-LISTEN): emit a design with `pd export emit`, compile its headless
harness, render a raw float64 file through it, and write 24-bit WAV. No audio is judged here; see make_listen_cands.py."""
import json
import os
import pathlib
import shlex
import subprocess
import sys

import numpy as np
import soundfile as sf

FS = 48000
OVERSAMPLE = 8  # the export's fixed oversampling (D-003): steps = samples x 8
ROOT = pathlib.Path(__file__).resolve().parents[2]
CIRCUITS = ROOT / "tests" / "fixtures" / "circuits"


def pd_command():
    text = os.environ.get("PD_CLI", "dotnet artifacts/pd/pd.dll")
    return shlex.split(text)


def emit(circuit, folder, name):
    """`pd export emit` of tests/fixtures/circuits/<circuit>.schx into <folder>; returns the manifest."""
    folder = pathlib.Path(folder).resolve()
    r = subprocess.run(pd_command() + ["export", "emit", str(CIRCUITS / f"{circuit}.schx"), "--out", str(folder), "--name", name],
                       capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0:
        sys.exit(f"pd export emit {circuit} exited {r.returncode}: {r.stdout[-600:]} {r.stderr[-600:]}")
    return json.loads((folder / "export.json").read_text(encoding="utf-8"))


def compile_harness(folder):
    """The generated engine and pd_engine_render, compiled with the C++ compiler directly (as tests/test_export.py does)."""
    folder = pathlib.Path(folder).resolve()
    exe = folder / "pd_engine_render"
    cxx = os.environ.get("CXX", "g++")
    cmd = [cxx, "-std=c++17", "-O2", "-Wall", "-Wextra", "-Werror", "-I", str(folder / "src"),
           str(folder / "harness" / "pd_engine_render.cpp"), str(folder / "src" / "Engine.cpp"), "-o", str(exe)]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=folder)
    if r.returncode != 0:
        sys.exit(f"compiling the harness in {folder} failed: {r.stdout[-1500:]} {r.stderr[-1500:]}")
    return exe


def render(exe, in_path, out_path, *extra):
    """Runs the harness; returns (samples, report) where report is the JSON object on its last standard-error line."""
    r = subprocess.run([str(pathlib.Path(exe).resolve()), "--in", str(pathlib.Path(in_path).resolve()), "--out", str(pathlib.Path(out_path).resolve()), *extra], capture_output=True, text=True, timeout=3600)
    if r.returncode != 0:
        sys.exit(f"pd_engine_render exited {r.returncode}: {r.stderr[-800:]}")
    last = [l for l in r.stderr.strip().splitlines() if l.strip()][-1]
    return np.fromfile(out_path, dtype="<f8"), json.loads(last)


def write_wav(path, x):
    sf.write(str(path), x, FS, subtype="PCM_24")


def rms_error_db(candidate, reference, skip=480):
    """20 log10 of the rms of (candidate - reference) over the rms of the reference, without the first `skip` samples
    (as the frozen accuracy tests, tests/conftest.py)."""
    n = min(len(candidate), len(reference))
    c, r = candidate[skip:n], reference[skip:n]
    return 20 * np.log10(max(np.sqrt(np.mean((c - r) ** 2)), 1e-300) / max(np.sqrt(np.mean(r ** 2)), 1e-300))
