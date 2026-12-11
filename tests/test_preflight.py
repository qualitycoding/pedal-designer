# FROZEN — DO NOT MODIFY (plan/PLAN.md, HANDOFF.md "The frozen suite")
"""Pre-flight checks (D-007, A-008). Fixtures pf_*.schx are derived by fixtures/make_fixtures.py."""
import pytest
from conftest import CIRCUITS, pd, pd_ok

def codes(problems):
    return sorted({p['code'] for p in problems})

@pytest.mark.parametrize('name', ['clipper', 'rc2', 'ts9', 'ce_amp', 'tone_stacks', 'fuzz_face'])
def test_T012_working_circuits_have_no_errors(name):
    """T-012: LiveSPICE circuits that simulate report no pre-flight errors and none of the new warnings
    (decision rule: a false positive narrows the check)."""
    j = pd_ok('preflight', CIRCUITS / f'{name}.schx')
    assert j['errors'] == [], j['errors']
    assert not {'BJT_CUTOFF', 'NO_DC_PATH', 'SHORTED_SOURCE'} & set(codes(j['warnings'])), j['warnings']

@pytest.mark.parametrize('fixture,code,element', [
    ('pf_no_ground', 'NO_GROUND', None),        # T-013
    ('pf_no_input', 'NO_INPUT', None),          # T-014
    ('pf_no_output', 'NO_OUTPUT', None),        # T-015
    ('pf_no_dc_path', 'NO_DC_PATH', 'C9'),      # T-016
    ('pf_shorted_rail', 'SHORTED_SOURCE', 'V9'),  # T-017
])
def test_T013_to_T017_errors(fixture, code, element):
    """T-013 to T-017: each faulty fixture reports its error code, with a plain-English message and, where one
    component is at fault, that component's name in `elements` or in the message (D-007)."""
    j = pd_ok('preflight', CIRCUITS / f'{fixture}.schx')
    found = [p for p in j['errors'] if p['code'] == code]
    assert found, f'{fixture}: expected {code}, got {j}'
    assert all(len(p['message']) >= 20 for p in found), found
    if element:
        assert any(element in p['elements'] or element in p['message'] for p in found), found

def test_T018_unconnected_terminal_warning():
    """T-018: the dangling end of R9 in pf_no_dc_path is reported as an unconnected terminal warning (existing
    LiveSPICE check kept, C-020)."""
    j = pd_ok('preflight', CIRCUITS / 'pf_no_dc_path.schx')
    assert 'UNCONNECTED_TERMINAL' in codes(j['warnings']), j['warnings']

def test_T019_bjt_cutoff_warning():
    """T-019: removing the bias resistor Rf from the common-emitter amplifier leaves Q1 cut off at the DC
    operating point (D-007 BJT_CUTOFF, judged by collector current); the unmodified circuit and the germanium Fuzz Face
    have no such warning (T-012)."""
    j = pd_ok('preflight', CIRCUITS / 'pf_bjt_cutoff.schx')
    found = [p for p in j['warnings'] if p['code'] == 'BJT_CUTOFF']
    assert found and any('Q1' in p['elements'] or 'Q1' in p['message'] for p in found), j

@pytest.mark.parametrize('fixture,element', [('pf_bad_value', 'R1'), ('pf_bad_diode', 'D1')])
def test_T044_invalid_value_reported(fixture, element):
    """T-044: a component value that is not a number (R1 = "foo"; a diode's IS = "foo") is reported as
    INVALID_VALUE naming the component, or the file is refused with exit 4 naming it; it never reaches a solve
    (D-007 INVALID_VALUE and its property classes)."""
    r = pd('preflight', CIRCUITS / f'{fixture}.schx', timeout=120)
    if r.returncode == 4:
        assert element in r.json['error'], r.json
    else:
        assert r.returncode == 0, (r.returncode, r.stderr[-400:])
        found = [p for p in r.json['errors'] if p['code'] == 'INVALID_VALUE']
        assert found and any(element in p['elements'] or element in p['message'] for p in found), r.json

def test_T043_malformed_schematic_refused(tmp_path):
    """T-043 (security, A-017): malformed or hostile schematic files are refused with exit 4 and a message, never
    an unhandled exception (exit 6) or a hang."""
    cases = {
        'truncated.schx': (CIRCUITS / 'rc2.schx').read_text(encoding='utf-8-sig')[:300],
        'notxml.schx': 'this is not xml',
        'entity.schx': '<?xml version="1.0"?><!DOCTYPE s [<!ENTITY x SYSTEM "file:///etc/passwd">]><Schematic>&x;</Schematic>',
        'unknowntype.schx': '<?xml version="1.0"?><Schematic Name="" Description="" PartNumber=""><Element Type="System.IO.File, System.IO" /></Schematic>',
    }
    for fname, text in cases.items():
        p = tmp_path / fname
        p.write_text(text, encoding='utf-8')
        for args in (('preflight', p), ('controls', p)):
            r = pd(*args, timeout=60)
            assert r.returncode == 4, (fname, args[0], r.returncode, r.stdout[-300:], r.stderr[-300:])
            assert r.json and r.json.get('error'), (fname, r.stdout)
            assert 'root:' not in r.stdout, 'external entity was resolved'
