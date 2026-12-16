#!/usr/bin/env python3
"""Show each CI check script failing once and passing once, on small synthetic inputs (skill
ci-gate-must-be-able-to-fail, rule 7). Run from the repository root; prints a transcript for docs/ci/.

Usage: demo_ci_checks.py
"""
import os
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"


def junit(cases):
    body = "".join(cases)
    return f'<testsuites><testsuite name="pytest" tests="{len(cases)}">{body}</testsuite></testsuites>'


def case(cls, name, state="passed", message=""):
    inner = {"passed": "", "skipped": "<skipped/>", "failed": f'<failure message="{message}">{message}</failure>'}[state]
    return f'<testcase classname="{cls}" name="{name}">{inner}</testcase>'


def run(label, script, args, cwd, env_extra=None):
    env = dict(os.environ, **(env_extra or {}))
    proc = subprocess.run([sys.executable, str(SCRIPTS / script)] + args, cwd=cwd, env=env, capture_output=True, text=True)
    print(f"--- {label}")
    print(f"$ python scripts/{script} {' '.join(args)}")
    for line in (proc.stdout + proc.stderr).strip().splitlines():
        print(f"    {line[:200]}")
    print(f"    exit code: {proc.returncode}")
    return proc.returncode


def main():
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        (t / "empty.xml").write_text(junit([]))
        (t / "one.xml").write_text(junit([case("tests.test_values", "test_T001_x")]))
        results.append(run("assert_tests_ran on a JUnit file with no testcases", "assert_tests_ran.py", ["empty.xml"], t) != 0)
        results.append(run("assert_tests_ran on a JUnit file with one testcase", "assert_tests_ran.py", ["one.xml"], t) == 0)
        results.append(run("assert_tests_ran on a missing file", "assert_tests_ran.py", ["missing.xml"], t) != 0)

        # frozen scope: needs a git repository with a manifest
        repo = t / "repo"
        (repo / "tests").mkdir(parents=True)
        (repo / "tests" / "a.py").write_text("x = 1\n")
        (repo / "tests" / "FROZEN_MANIFEST.sha256").write_text("0" * 64 + "  tests/a.py\n")
        subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
        subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
        many = junit([case("tests.test_a", f"test_T{i:03d}_x") for i in range(1, 100)])
        skipped = junit([case("tests.test_a", f"test_T{i:03d}_x", "skipped" if i == 5 else "passed") for i in range(1, 100)])
        (repo / "many.xml").write_text(many)
        (repo / "skipped.xml").write_text(skipped)
        results.append(run("check_frozen_scope with a skipped frozen testcase", "check_frozen_scope.py", ["skipped.xml"], repo) != 0)
        results.append(run("check_frozen_scope with 99 passing testcases", "check_frozen_scope.py", ["many.xml"], repo) == 0)
        (repo / "conftest.py").write_text("")
        results.append(run("check_frozen_scope with a root conftest.py", "check_frozen_scope.py", ["many.xml"], repo) != 0)

        # allowed red
        red = junit([case("tests.test_values", "test_T001_x", "failed", "assert 1 == 2")])
        (t / "red.xml").write_text(red)
        (t / "listed.txt").write_text("tests/test_values.py::test_T001_x owner-step: S-005\n")
        (t / "none.txt").write_text("# nothing accepted\n")
        results.append(run("check_allowed_red with a red testcase that is not listed", "check_allowed_red.py", ["red.xml", "none.txt"], t) != 0)
        results.append(run("check_allowed_red with the red testcase listed", "check_allowed_red.py", ["red.xml", "listed.txt"], t) == 0)
        (t / "pass.xml").write_text(junit([case("tests.test_values", "test_T001_x")]))
        results.append(run("check_allowed_red with a listed testcase that passed (stale entry)", "check_allowed_red.py", ["pass.xml", "listed.txt"], t) != 0)

        # gate entries
        (t / "GATE-G-005-r1.md").write_text("# GATE\n- Status: ANSWERED\n- Response: accept-as-risk\n")
        node = "tests/test_perf.py::test_T030_live_engine_budget"
        accepted = '{"assertion": "AssertionError: (\'ubuntu-24.04\', {\'mean_us_per_sample\': #, \'over_half_fraction\': #})", "db": [], "dict": {"mean_us_per_sample": 6.0, "over_half_fraction": 0.0002}}'
        (t / "gate.txt").write_text(f"{node} gate: GATE-G-005-r1.md os: ubuntu-24.04 accepted: {accepted}\n")

        def perf(msg):
            return junit([case("tests.test_perf", "test_T030_live_engine_budget", "failed", msg)])
        same = "AssertionError: ('ubuntu-24.04', {'mean_us_per_sample': 6.3, 'over_half_fraction': 0.0003})"
        (t / "g_same.xml").write_text(perf(same))
        (t / "g_other.xml").write_text(perf("AssertionError: ('ubuntu-24.04', {'mean_us_per_sample': 6.3})"))
        (t / "g_second.xml").write_text(perf("AssertionError: ('ubuntu-24.04', {'mean_us_per_sample': 6.3, 'over_half_fraction': 0.0100})"))
        (t / "g_nofigure.xml").write_text(perf("RuntimeError: compile error in Engine.cpp"))
        env = {"RUNNER_CLASS": "ubuntu-24.04"}
        results.append(run("gate entry, the accepted failure within tolerance", "check_allowed_red.py", ["g_same.xml", "gate.txt"], t, env) == 0)
        results.append(run("gate entry, a different assertion of the same test", "check_allowed_red.py", ["g_other.xml", "gate.txt"], t, env) != 0)
        results.append(run("gate entry, a second figure that regressed", "check_allowed_red.py", ["g_second.xml", "gate.txt"], t, env) != 0)
        results.append(run("gate entry, a failure with no figure", "check_allowed_red.py", ["g_nofigure.xml", "gate.txt"], t, env) != 0)
        results.append(run("gate entry, the right failure on another runner", "check_allowed_red.py", ["g_same.xml", "gate.txt"], t, {"RUNNER_CLASS": "windows-2022"}) != 0)

        # required tests_extra
        (t / "extra_ok.xml").write_text(junit([case("tests_extra.test_a", "test_one")]))
        (t / "extra_skip.xml").write_text(junit([case("tests_extra.test_a", "test_one", "skipped")]))
        (t / "req.txt").write_text("tests_extra.test_a::test_one any\n")
        results.append(run("check_required_extra with a required testcase skipped", "check_required_extra.py", ["extra_skip.xml", "req.txt"], t, env) != 0)
        results.append(run("check_required_extra with a required testcase passed", "check_required_extra.py", ["extra_ok.xml", "req.txt"], t, env) == 0)
        (t / "skipok_noreason.txt").write_text("skip-ok: tests_extra.test_a::test_one ubuntu-24.04\n")
        results.append(run("check_required_extra with a skip-ok line without a reason", "check_required_extra.py", ["extra_skip.xml", "skipok_noreason.txt"], t, env) != 0)
        # xUnit
        ns = "http://microsoft.com/schemas/VisualStudio/TeamTest/2010"

        def trx(tests):
            units = "".join(f'<UnitTest id="{i}"><TestMethod className="{c}" name="{n}"/></UnitTest>' for i, (c, n, _) in enumerate(tests))
            rows = "".join(f'<UnitTestResult testId="{i}" outcome="{o}"/>' for i, (_, _, o) in enumerate(tests))
            return f'<TestRun xmlns="{ns}"><Results>{rows}</Results><TestDefinitions>{units}</TestDefinitions></TestRun>'

        (t / "none.trx").write_text(trx([]))
        (t / "pass.trx").write_text(trx([("A.B", "Concurrent", "Passed")]))
        (t / "fail.trx").write_text(trx([("A.B", "Concurrent", "Failed")]))
        (t / "xreq.txt").write_text("A.B.Concurrent any\n")
        results.append(run("check_xunit on a TRX with no tests", "check_xunit.py", ["xreq.txt", "none.trx"], t, env) != 0)
        results.append(run("check_xunit with the required test failed", "check_xunit.py", ["xreq.txt", "fail.trx"], t, env) != 0)
        results.append(run("check_xunit with the required test passed", "check_xunit.py", ["xreq.txt", "pass.trx"], t, env) == 0)
    print()
    print("every check behaved as expected" if all(results) else "AT LEAST ONE CHECK DID NOT BEHAVE AS EXPECTED")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
