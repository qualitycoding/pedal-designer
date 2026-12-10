# FROZEN — DO NOT MODIFY (plan/PLAN.md, HANDOFF.md "The frozen suite")
"""Value entry (D-005, A-008 'pedal shorthand'). Expected values come from fixtures/values_expected.json, written by
the oracle fixtures/make_values.py, never typed by hand."""
import json, math
import pytest
from conftest import FIX, pd, pd_ok

EXPECTED = json.loads((FIX / 'values_expected.json').read_text(encoding='utf-8'))

@pytest.mark.parametrize('case', EXPECTED['rkm'], ids=lambda c: f"{c['text']}|{c['unit']}")
def test_T001_rkm_values(case):
    """T-001: RKM forms parse to the oracle's value (D-005 rule 2); canonical text re-parses to the same value."""
    j = pd_ok('value', 'parse', case['text'], '--unit', case['unit'])
    assert math.isclose(j['value'], case['value'], rel_tol=1e-12), j
    again = pd_ok('value', 'parse', j['canonical'], '--unit', case['unit'])
    assert math.isclose(again['value'], case['value'], rel_tol=1e-9), (j, again)

@pytest.mark.parametrize('case', EXPECTED['refused'], ids=lambda c: f"{c['text']}|{c['unit']}|{c['reason']}")
def test_T002_refused_values(case):
    """T-002: malformed, wrong-unit, negative and non-finite entries are refused with exit 4 and a message (D-005)."""
    r = pd('value', 'parse', case['text'], '--unit', case['unit'])
    assert r.returncode == 4, (r.returncode, r.stdout, r.stderr)
    assert r.json and r.json.get('error'), r.stdout

@pytest.mark.parametrize('case', EXPECTED['si'], ids=lambda c: f"{c['text']}|{c['unit']}")
def test_T003_si_values_still_accepted(case):
    """T-003: LiveSPICE's own forms keep working (D-005 rule 1)."""
    j = pd_ok('value', 'parse', case['text'], '--unit', case['unit'])
    assert math.isclose(j['value'], case['value'], rel_tol=1e-12), j
