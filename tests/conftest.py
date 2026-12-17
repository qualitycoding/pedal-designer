# FROZEN — DO NOT MODIFY (plan/PLAN.md, HANDOFF.md "The frozen suite")
"""Shared helpers for the frozen acceptance suite. The command under test is the `pd` CLI named by PD_CLI
(plan/DECISIONS.md D-009, Interfaces), for example PD_CLI="dotnet artifacts/pd/pd.dll" or the stub
PD_CLI="python3 tests/stub/pd_stub.py"."""
import json, os, pathlib, shlex, subprocess, sys
import numpy as np
import pytest

ROOT = pathlib.Path(__file__).resolve().parent
FIX = ROOT / 'fixtures'
CIRCUITS = FIX / 'circuits'
REFS = FIX / 'refs'
FS = 48000
SKIP_SAMPLES = 480  # the first 10 ms, before both engine and reference have settled from t = 0

def pd_command():
    """The pd command line from PD_CLI, with its executable resolved to an absolute path against the current PATH,
    so tests that run pd with a restricted PATH (T-025) still start it."""
    import shutil
    cmd = os.environ.get('PD_CLI')
    if not cmd:
        pytest.fail('PD_CLI is not set: it must name the pd command (plan/DECISIONS.md D-009)')
    argv = shlex.split(cmd, posix=(os.name != 'nt'))
    exe = shutil.which(argv[0])
    assert exe, f'PD_CLI executable {argv[0]!r} not found on PATH'
    return [exe] + argv[1:]

class Result:
    def __init__(self, proc):
        self.returncode = proc.returncode
        self.stdout = proc.stdout
        self.stderr = proc.stderr
        try:
            self.json = json.loads(proc.stdout) if proc.stdout.strip() else None
        except json.JSONDecodeError:
            self.json = None

def pd(*args, timeout=600, env=None):
    proc = subprocess.run(pd_command() + [str(a) for a in args], capture_output=True, text=True,
                          encoding='utf-8', timeout=timeout, env=env)
    return Result(proc)

def pd_ok(*args, **kw):
    r = pd(*args, **kw)
    assert r.returncode == 0, f'pd {" ".join(map(str, args))} exited {r.returncode}: {r.stdout[-800:]} {r.stderr[-800:]}'
    assert isinstance(r.json, dict), f'pd {args[0]} did not print one JSON object: {r.stdout[-400:]}'
    return r.json

def read_f64(path):
    return np.fromfile(path, dtype='<f8')

def rms_error_db(y, ref, skip=SKIP_SAMPLES):
    """RMS of (y - ref) relative to RMS of ref, in dB, after the first `skip` samples."""
    assert len(y) == len(ref), f'length {len(y)} != reference length {len(ref)}'
    assert np.all(np.isfinite(y)), 'output contains non-finite samples'
    d = y[skip:] - ref[skip:]
    r = np.sqrt(np.mean(ref[skip:] ** 2))
    assert r > 0, 'reference is silent'
    e = np.sqrt(np.mean(d ** 2))
    return -400.0 if e == 0 else 20 * np.log10(e / r)

def render(schematic, inp, out, *extra):
    return pd_ok('render', schematic, '--in', inp, '--out', out, *extra)

@pytest.fixture
def input48(tmp_path):
    p = tmp_path / 'input_48k.f64'
    p.write_bytes((REFS / 'input_48k.f64').read_bytes())
    return p

def make_test_input(rate, path):
    """The fixtures' test input (fixtures/make_refs.py test_input) synthesised at `rate` Hz and written as f64le."""
    dur = 0.25
    n = int(rate * dur)
    tt = np.arange(n) / rate
    sig = sum(np.sin(2 * np.pi * 82.41 * k * tt) / k for k in range(1, 6))
    sig /= np.max(np.abs(sig))
    (np.where(tt < dur / 2, 0.5, 1.0) * sig).astype('<f8').tofile(path)
    return path
