"""S-010 action 4 (plan/PLAN.md): the pre-flight cost checks (D-008 "Cost warning", AA-39, PM4-08) and the registry check of the
server's export.build. Each testcase is listed in ci/required_extra.txt."""
import json
import os
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tests"))
from conftest import CIRCUITS, pd, pd_ok  # noqa: E402


def codes(problems):
    return [p["code"] for p in problems]


def preflight(circuit):
    result = pd_ok("preflight", CIRCUITS / f"{circuit}.schx")
    folder = pathlib.Path("artifacts")
    folder.mkdir(exist_ok=True)
    with open(folder / "preflight-cost.txt", "a", encoding="utf-8") as log:
        log.write(f"{circuit}: errors {codes(result['errors'])} warnings {[(p['code'], p['message']) for p in result['warnings']]}\n")
    return result


def bench_figures(schematic):
    r = pd("bench", schematic, "--seconds", "2", "--block", "128")
    j = r.json or {}
    return f"{pathlib.Path(schematic).name}: exit {r.returncode} capped_steps {j.get('capped_steps')} mean_us {j.get('mean_us_per_sample')}"


def test_fuzz_face_cost_check_runs_and_records_its_figures():
    """The plan expected the Fuzz Face to earn NEWTON_CAPPED (PLAN.md S-010 action 4); measured at 07c842a and the commit after it: its 365 capped steps
    in the two seconds are 0.095 % of one second's steps, and none fall in the measured second, so it does not (DEV-010). The
    thresholds are tested on constructed results in xUnit (PreflightBenchTests); here the real check must run without a failure."""
    result = preflight("fuzz_face")
    unstable = pathlib.Path(__file__).resolve().parent.parent / "Dependencies" / "LiveSPICE" / "Tests" / "Unstable" / "Fuzz Face.schx"
    figures = [bench_figures(CIRCUITS / "fuzz_face.schx"), bench_figures(CIRCUITS / "ts9.schx")]
    if unstable.exists():
        figures.append(bench_figures(unstable))
    with open(pathlib.Path("artifacts") / "preflight-cost.txt", "a", encoding="utf-8") as log:
        log.write("\n".join(figures) + "\n")
    assert result["errors"] == [], result["errors"]
    assert "BENCH_SKIPPED" not in codes(result["warnings"]), result["warnings"]


def test_ts9_does_not_warn_of_the_solver_limit():
    result = preflight("ts9")
    assert "NEWTON_CAPPED" not in codes(result["warnings"]), result["warnings"]
    assert "BENCH_FAILED" not in codes(result["errors"]), result["errors"]


def test_a_circuit_with_an_error_skips_the_cost_check():
    result = preflight("pf_no_ground")
    assert result["errors"], result
    assert "BENCH_SKIPPED" in codes(result["warnings"]), result["warnings"]
    assert not {"OVER_BUDGET", "NEWTON_CAPPED"} & set(codes(result["warnings"])), result["warnings"]


def test_server_build_refuses_a_folder_it_did_not_emit(tmp_path):
    out = tmp_path / "export"
    pd_ok("export", "emit", CIRCUITS / "rc2.schx", "--out", out, "--name", "NotMine")
    env = dict(os.environ, PD_SETTINGS_DIR=tempfile.gettempdir())
    r = pd("server-op", "export.build", "--args", json.dumps({"dir": str(out)}), env=env)
    assert r.returncode == 4, (r.returncode, r.stdout[-400:], r.stderr[-400:])
    assert "was not written by export.emit in this session" in r.stdout, r.stdout
    assert not any(p.suffix == ".vst3" for p in out.rglob("*"))
