# FROZEN — DO NOT MODIFY (plan/PLAN.md, HANDOFF.md "The frozen suite")
"""Blocks ("My Blocks", D-006, A-008)."""
import numpy as np
from conftest import CIRCUITS, pd, pd_ok, read_f64, render, rms_error_db

def test_T040_capture_round_trip(tmp_path, input48):
    """T-040: capturing R2 and C2 of rc2 into a block and replacing them with one instance leaves the circuit
    unchanged: renders agree to -120 dB; the block has two ports P1, P2."""
    lib = tmp_path / 'blocks'
    replaced = tmp_path / 'rc2_with_block.schx'
    j = pd_ok('block', 'capture', CIRCUITS / 'rc2.schx', '--select', 'R2,C2', '--name', 'RcStage',
              '--out', lib, '--replace-out', replaced)
    assert [p['name'] for p in j['ports']] == ['P1', 'P2'], j['ports']
    assert (lib / 'RcStage.schx').is_file() and replaced.is_file()
    a, b = tmp_path / 'a.f64', tmp_path / 'b.f64'
    render(CIRCUITS / 'rc2.schx', input48, a)
    render(replaced, input48, b)
    assert rms_error_db(read_f64(b), read_f64(a)) <= -120.0
    pre = pd_ok('preflight', replaced)
    assert pre['errors'] == [], pre

def test_T041_capture_refuses_io_components(tmp_path):
    """T-041: a selection containing the Input (V1) or the Speaker (O1) is refused with exit 4 (D-006)."""
    for sel in ('V1,R1', 'O1,C2'):
        r = pd('block', 'capture', CIRCUITS / 'rc2.schx', '--select', sel, '--name', 'Bad', '--out', tmp_path / 'b')
        assert r.returncode == 4 and r.json and r.json.get('error'), (sel, r.stdout, r.stderr)

def test_T042_deep_nesting_is_safe(tmp_path):
    """T-042 (security, A-017): a schematic with 5000 nested subcircuit components is answered with exit 0 or 4
    within 120 s, never a crash (exit 6) or a stack overflow (D-006: nesting deeper than 64 levels is refused)."""
    T = 'Circuit, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null'
    depth = 5000
    body = (f'<Component _Type="Circuit.Circuit, {T}" Name="X">' * depth) + ('</Component>' * depth)
    text = ('<?xml version="1.0" encoding="utf-8"?>\n<Schematic Name="" Description="" PartNumber="">\n'
            f'  <Element Type="Circuit.Symbol, {T}" Rotation="0" Flip="false" Position="0,0">{body}</Element>\n</Schematic>\n')
    p = tmp_path / 'deep.schx'
    p.write_text(text, encoding='utf-8')
    for cmd in ('preflight', 'controls'):
        r = pd(cmd, p, timeout=120)
        assert r.returncode == 4, (cmd, r.returncode, r.stdout[-300:], r.stderr[-400:])
        assert 'StackOverflow' not in r.stderr, r.stderr[-400:]
