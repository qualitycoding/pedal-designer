# FROZEN — DO NOT MODIFY (plan/PLAN.md, HANDOFF.md "The frozen suite")
"""CI honesty (Rule 14; skill ci-gate-must-be-able-to-fail). Static checks over the repository's workflows."""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent

def workflows():
    return sorted((ROOT / '.github' / 'workflows').glob('*.yml'))

def test_T080_no_failure_swallowing():
    """T-080: no workflow uses `|| true`, `continue-on-error: true` or `set +e`, and every run step that pipes runs
    with bash and pipefail."""
    files = workflows()
    assert files, 'no workflows found'
    for f in files:
        text = f.read_text(encoding='utf-8')
        for bad in ('|| true', 'continue-on-error: true', 'set +e'):
            assert bad not in text, f'{f.name}: {bad}'
        assert re.search(r'shell:\s*bash', text) and 'set -euo pipefail' in text, f'{f.name}: bash with pipefail not used'

def test_T081_test_jobs_assert_count():
    """T-081: every workflow step that runs pytest passes --junitxml and a later step fails when the junit file
    reports zero tests (scripts/assert_tests_ran.py)."""
    files = workflows()
    assert files and any('pytest' in f.read_text(encoding='utf-8') for f in files), 'no workflow runs pytest'
    for f in files:
        text = f.read_text(encoding='utf-8')
        if 'pytest' in text:
            assert '--junitxml' in text and 'assert_tests_ran.py' in text, f.name

def test_T082_runner_labels_pinned():
    """T-082: jobs use the pinned runner labels ubuntu-24.04 and windows-2022 only, never -latest (protocol 3.9)."""
    files = workflows()
    assert files, 'no workflows found'
    for f in files:
        text = f.read_text(encoding='utf-8')
        assert '-latest' not in text, f.name
        for label in re.findall(r'runs-on:\s*\$?\{?\{?\s*([\w.-]+)', text):
            assert label in ('ubuntu-24.04', 'windows-2022', 'matrix.os'), (f.name, label)
