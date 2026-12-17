# FROZEN — DO NOT MODIFY (plan/PLAN.md, HANDOFF.md "The frozen suite")
"""Real-time budgets (A-016: 48 kHz, 128-sample blocks, under 25 % of one core for a typical two-transistor fuzz;
'without stutter' read as at most 0.1 % of blocks taking more than half their duration, after a 1 s warm-up that
the bench excludes; amended after pre-mortem PM-11: a single maximum is dominated by shared-runner jitter). Targets are unmeasured defaults
(lesson L-20261009T234100Z); a miss on a runner halts at G-005 (plan/DECISIONS.md). They apply to the CI runner
named in RUNNER_CLASS (ubuntu-24.04 or windows-2022, x64), which the CI job sets."""
import os
import pytest
from conftest import CIRCUITS, pd_ok

MEAN_BUDGET_US = 0.25 * 1e6 / 48000     # 25 % of real time per output sample: 5.208 us
OVER_HALF_LIMIT = 0.001   # fraction of measured blocks allowed above half their duration

def runner_class():
    rc = os.environ.get('RUNNER_CLASS')
    assert rc in ('ubuntu-24.04', 'windows-2022'), f'RUNNER_CLASS must name the CI runner, got {rc!r}'
    return rc

def test_T030_live_engine_budget():
    """T-030: the live (C#) engine runs the Fuzz Face with both pots swept continuously within budget."""
    runner = runner_class()
    j = pd_ok('bench', CIRCUITS / 'fuzz_face.schx', '--seconds', '10', '--block', '128', '--pot-sweep', timeout=900)
    assert j['blocks'] >= 3300 and j['warmup_blocks'] >= 375, j
    assert j['mean_us_per_sample'] <= MEAN_BUDGET_US, (runner, j)
    assert j['over_half_fraction'] <= OVER_HALF_LIMIT, (runner, j)

def test_T031_exported_engine_budget(tmp_path):
    """T-031: the exported C++ engine meets the same budget on the same runner."""
    runner = runner_class()
    out = tmp_path / 'ff'
    pd_ok('export', 'emit', CIRCUITS / 'fuzz_face.schx', '--out', out, '--name', 'FuzzFace')
    j = pd_ok('bench', CIRCUITS / 'fuzz_face.schx', '--seconds', '10', '--block', '128', '--pot-sweep',
              '--engine', 'cpp', '--export-dir', out, timeout=900)
    assert j['blocks'] >= 3300 and j['warmup_blocks'] >= 375, j
    assert j['mean_us_per_sample'] <= MEAN_BUDGET_US, (runner, j)
    assert j['over_half_fraction'] <= OVER_HALF_LIMIT, (runner, j)
