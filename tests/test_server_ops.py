# FROZEN — DO NOT MODIFY (plan/PLAN.md, HANDOFF.md "The frozen suite")
"""Server ops behind the editor (D-005 to D-008 'Server ops added'), called through the server's own dispatcher by
`pd server-op` (no socket)."""
import json, math
from conftest import CIRCUITS, pd_ok

def doc(name):
    return {'document': {'schx': (CIRCUITS / f'{name}.schx').read_text(encoding='utf-8-sig')}}

def test_T050_values_check_accepts_rkm():
    """T-050: values.check accepts '4k7' for a resistance and returns the canonical text that parses to 4700."""
    j = pd_ok('server-op', 'values.check', '--args', json.dumps({'value': '4k7', 'unit': 'ohm'}))
    assert j.get('ok') is True, j
    back = pd_ok('value', 'parse', j['canonical'], '--unit', 'ohm')
    assert math.isclose(back['value'], 4700.0, rel_tol=1e-12)

def test_T051_preflight_op():
    """T-051: preflight.run reports NO_GROUND for the fixture without a ground."""
    j = pd_ok('server-op', 'preflight.run', '--args', json.dumps(doc('pf_no_ground')))
    assert any(p['code'] == 'NO_GROUND' for p in j['errors']), j

def test_T052_blocks_capture_op(tmp_path):
    """T-052: blocks.capture writes the block into the library folder given and lists it in blocks.list."""
    args = doc('rc2') | {'select': ['R2', 'C2'], 'name': 'RcStage', 'library': str(tmp_path)}
    j = pd_ok('server-op', 'blocks.capture', '--args', json.dumps(args))
    assert (tmp_path / 'RcStage.schx').is_file(), j
    lst = pd_ok('server-op', 'blocks.list', '--args', json.dumps({'library': str(tmp_path)}))
    assert [b['name'] for b in lst['blocks']] == ['RcStage'], lst

def test_T053_export_emit_op(tmp_path):
    """T-053: export.emit writes the manifest, and the editor's preview uses the same engine settings as the export
    (D-003; pre-mortem PM2-01)."""
    out = tmp_path / 'e'
    j = pd_ok('server-op', 'export.emit', '--args', json.dumps(doc('rc2') | {'name': 'Rc', 'out': str(out)}))
    assert (out / 'export.json').is_file() and j['name'] == 'Rc', j
    s = pd_ok('server-op', 'export.engineSettings', '--args', json.dumps({}))
    want = {'oversample': 8, 'iteration_cap': 8, 'resampling': 'linear'}
    assert s['preview'] == want and s['export'] == want, s  # the editor hears what is exported (pre-mortem PM2-01)
    assert {k: j[k] for k in want} == want, j
