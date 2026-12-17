# FROZEN — DO NOT MODIFY (plan/PLAN.md, HANDOFF.md "The frozen suite")
"""Live engine accuracy against ngspice references (D-011; threshold derived in spike SP02: an engine with
LiveSPICE's numerics at 8x reached -107 dB (clipper) and -117 dB (rc2); -80 dB leaves at least 27 dB of margin while
a 10 % component error gives about -20 dB, so the test can fail)."""
import pytest
from conftest import CIRCUITS, REFS, read_f64, render, rms_error_db

THRESHOLD_DB = -80.0

@pytest.mark.parametrize('name', ['clipper', 'rc2'])
def test_T010_T011_engine_matches_ngspice(name, tmp_path, input48):
    """T-010 (clipper) and T-011 (rc2): `pd render` at 8x oversampling agrees with the ngspice reference to
    THRESHOLD_DB rms after the first 10 ms."""
    out = tmp_path / 'out.f64'
    j = render(CIRCUITS / f'{name}.schx', input48, out, '--oversample', '8')
    assert j['samples'] == 12000 and j['sample_rate'] == 48000, j
    err = rms_error_db(read_f64(out), read_f64(REFS / f'{name}_ref_48k.f64'))
    assert err <= THRESHOLD_DB, f'{name}: {err:.1f} dB'
