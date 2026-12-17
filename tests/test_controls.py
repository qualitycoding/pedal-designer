# FROZEN — DO NOT MODIFY (plan/PLAN.md, HANDOFF.md "The frozen suite")
"""Controls and live pots (A-008 'live audio with real-time pots and switches'; D-006 control naming)."""
import numpy as np
from conftest import CIRCUITS, pd_ok, read_f64, render, rms_error_db

def test_T004_nested_controls_are_qualified():
    """T-004: pots inside subcircuit instances are listed as <instance>/<name>, so two instances of one block
    give six distinct controls (D-006; fixture tone_stacks.schx has instances X1 and X2 with Treble, Bass, Mid)."""
    j = pd_ok('controls', CIRCUITS / 'tone_stacks.schx')
    names = sorted(p['name'] for p in j['pots'])
    assert names == sorted(f'{i}/{n}' for i in ('X1', 'X2') for n in ('Treble', 'Bass', 'Mid')), names
    assert all(abs(p['position'] - 0.5) < 1e-12 for p in j['pots']), j['pots']

def test_T005_instances_move_independently(tmp_path, input48):
    """T-005: moving X1/Treble alone changes the output, and differs from moving X2/Treble alone (no accidental
    ganging; D-006)."""
    base, a, b = (tmp_path / f'{k}.f64' for k in ('base', 'a', 'b'))
    s = CIRCUITS / 'tone_stacks.schx'
    render(s, input48, base)
    render(s, input48, a, '--pot', 'X1/Treble=1')
    render(s, input48, b, '--pot', 'X2/Treble=1')
    yb, ya, yx = read_f64(base), read_f64(a), read_f64(b)
    assert rms_error_db(ya, yb) > -60, 'moving X1/Treble did not change the output'
    assert rms_error_db(ya, yx) > -60, 'X1/Treble and X2/Treble act as one control'

def test_T006_pot_automation_is_continuous(tmp_path, input48):
    """T-006: a pot moved mid-render (--pot-at) changes the output after the move and not before it, with no
    non-finite samples (A-008 live pots; SpiceForge renderer semantics, C-019)."""
    s = CIRCUITS / 'ts9.schx'
    fixed, moved = tmp_path / 'fixed.f64', tmp_path / 'moved.f64'
    ctl = pd_ok('controls', s)
    name = ctl['pots'][0]['name']
    render(s, input48, fixed)
    render(s, input48, moved, '--pot-at', f'0.125:{name}=1')
    y0, y1 = read_f64(fixed), read_f64(moved)
    cut = int(0.125 * 48000)
    assert np.all(np.isfinite(y1))
    assert np.max(np.abs(y1[:cut] - y0[:cut])) < 1e-9, 'output changed before the pot moved'
    assert np.sqrt(np.mean((y1[cut:] - y0[cut:]) ** 2)) > 1e-6, 'output did not change after the pot moved'
