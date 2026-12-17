"""S-009 action 0a (D-018, AA-37): the exported engine starts from the DC state of the export-time control positions and never
settles. For each T-032 case that sets a pot before the first sample, `pd render` is run on silence at the export-time positions
and at the static T-032 values, and the settled outputs are compared. A difference above 1 mV is a TEST_CHALLENGE to the
planner. `pd render` reports the output only, so the comparison is at the output node; the result is written to
artifacts/dc-compare.txt and shown as a notice by CI."""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tests"))
import pytest  # noqa: E402
from conftest import CIRCUITS, FS, pd_ok, read_f64, render  # noqa: E402

LIMIT_V = 1e-3

# (circuit, {parameter name or id: plain value}) as in tests/test_export.py::test_T032_control_layer_parity
CASES = [
    ("ts9_log", {"Level": 0.13, "Drive": 0.71}),
    ("ts9_log", {"Level": 0.37}),
    ("blues_breaker", {0: 0.6}),
    ("ts9", {}),
    ("sp3t", {}),
]


def settled_output(circuit, params, tmp_path, tag):
    manifest = pd_ok("export", "emit", CIRCUITS / f"{circuit}.schx", "--out", tmp_path / f"emit_{tag}", "--name", "DcCheck")
    names = {p["id"]: p["name"] for p in manifest["parameters"]}
    kinds = {p["id"]: p["kind"] for p in manifest["parameters"]}
    args = []
    for key, value in params.items():
        pid = key if isinstance(key, int) else next(i for i, n in names.items() if n == key)
        args += ["--pot" if kinds[pid] == "pot" else "--switch", f"{names[pid]}={value}"]
    inp = tmp_path / f"silence_{tag}.f64"
    np.zeros(FS, dtype="<f8").tofile(inp)
    out = tmp_path / f"out_{tag}.f64"
    render(CIRCUITS / f"{circuit}.schx", inp, out, *args)
    y = read_f64(out)
    assert np.all(np.isfinite(y))
    return float(np.mean(y[-FS // 10:]))


@pytest.mark.parametrize("circuit,params", CASES, ids=[f"{c}-{'-'.join(map(str, p)) or 'default'}" for c, p in CASES])
def test_export_time_and_static_dc_points_agree(circuit, params, tmp_path):
    at_export = settled_output(circuit, {}, tmp_path, "export")
    at_static = settled_output(circuit, params, tmp_path, "static")
    difference = abs(at_export - at_static)
    folder = pathlib.Path("artifacts")
    folder.mkdir(exist_ok=True)
    with open(folder / "dc-compare.txt", "a", encoding="utf-8") as log:
        log.write(f"{circuit} {params or 'no static values'}: export-time {at_export:.6f} V, static {at_static:.6f} V, "
                  f"difference {difference * 1000:.4f} mV\n")
    assert difference <= LIMIT_V, f"{circuit} {params}: {difference * 1000:.3f} mV at the output (TEST_CHALLENGE, D-018)"
