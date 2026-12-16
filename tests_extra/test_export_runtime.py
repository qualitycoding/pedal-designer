"""S-010 action 2a (plan/PLAN.md): checks of the exported plug-in's DSP, its build and its cache that the frozen suite does not
make. C++ checks use tests_extra/cpp/pd_dsp_tests.cpp, compiled with -DPD_TESTING against an export's src folder; builds go
through `pd export build` and pluginval, as T-024 does. Each testcase is listed in ci/required_extra.txt with its runner."""
import json
import os
import pathlib
import platform
import re
import shutil
import stat
import subprocess
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "tests"))
import pytest  # noqa: E402
from conftest import CIRCUITS, pd, pd_command, pd_ok, read_f64, rms_error_db  # noqa: E402

CXX = os.environ.get("CXX", "g++")
MSVC = CXX == "cl"
LINUX = sys.platform.startswith("linux")
WINDOWS = sys.platform == "win32"
DRIVER = HERE / "cpp" / "pd_dsp_tests.cpp"
ARTIFACTS = ROOT / "artifacts"


# ---- helpers ---------------------------------------------------------------------------------------------------------

def emit(folder, schematic, name):
    out = pathlib.Path(folder) / f"export_{name}"
    manifest = pd_ok("export", "emit", schematic, "--out", out, "--name", name)
    return out, manifest


def compile_cpp(out, sources, exe, defines=(), sanitize=None, optimise=True):
    """Compiles `sources` against the export's src folder with the runner's C++ compiler (CXX: cl on Windows, else g++)."""
    exe = pathlib.Path(exe)
    if MSVC:
        cmd = ["cl", "/nologo", "/std:c++17", "/O2" if optimise else "/Od", "/fp:precise", "/EHsc", f"/I{out / 'src'}"]
        cmd += [f"/D{d}" for d in defines] + [str(s) for s in sources] + [f"/Fe{exe}", f"/Fo{exe.parent}{os.sep}"]
    else:
        cmd = [CXX, "-std=c++17", "-O2" if optimise else "-O1", "-ffp-contract=off", "-pthread", "-I", str(out / "src")]
        cmd += [f"-D{d}" for d in defines]
        if sanitize:
            cmd += [f"-fsanitize={sanitize}", "-g", "-fno-omit-frame-pointer"]
        cmd += [str(s) for s in sources] + ["-o", str(exe)]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=exe.parent)
    assert r.returncode == 0, f"compile failed: {' '.join(cmd[:6])}...\n{r.stdout[-2500:]}\n{r.stderr[-2500:]}"
    return exe


_exports = {}
_binaries = {}


def export_of(tmp_path_factory, circuit):
    if circuit not in _exports:
        folder = tmp_path_factory.mktemp(f"exp_{circuit}")
        _exports[circuit] = emit(folder, CIRCUITS / f"{circuit}.schx", "RuntimeTest")
    return _exports[circuit]


def driver_for(tmp_path_factory, circuit, defines=("PD_TESTING",), sanitize=None):
    key = (circuit, tuple(defines), sanitize)
    if key not in _binaries:
        out, _ = export_of(tmp_path_factory, circuit)
        folder = pathlib.Path(tmp_path_factory.mktemp("bin"))
        exe = folder / ("pd_dsp_tests.exe" if WINDOWS else "pd_dsp_tests")
        _binaries[key] = compile_cpp(out, [DRIVER, out / "src" / "Engine.cpp"], exe, defines, sanitize, optimise=sanitize is None)
    return _binaries[key]


def run_driver(exe, mode, wrap_tsan=False, timeout=900):
    cmd = [str(exe), mode]
    if wrap_tsan:
        cmd = ["setarch", platform.machine(), "-R"] + cmd  # TSan needs a fixed address-space layout (skill: tsan-unexpected-memory-mapping)
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def pluginval_ok(vst3):
    pluginval = os.environ.get("PLUGINVAL")
    assert pluginval, "PLUGINVAL must be set (plan/PLAN.md S-004)"
    r = subprocess.run([pluginval, "--strictness-level", "5", "--timeout-ms", "120000", "--validate", str(vst3)],
                       capture_output=True, text=True, timeout=1800)
    log = r.stdout + r.stderr
    assert r.returncode == 0, log[-3000:]
    assert "Num plugins found: 1" in log, log[-1500:]
    assert "SUCCESS" in log and "FAILURE" not in log, log[-3000:]


def build_and_validate(out, env=None):
    iplug2 = os.environ.get("IPLUG2_DIR")
    assert iplug2, "IPLUG2_DIR must be set (plan/PLAN.md S-004)"
    built = pd_ok("export", "build", out, "--iplug2", iplug2, timeout=3600, env=env)
    vst3 = pathlib.Path(built["vst3"])
    assert vst3.exists() and vst3.suffix == ".vst3", built
    pluginval_ok(vst3)
    return vst3


def signal48(seconds=1.0):
    n = int(48000 * seconds)
    t = np.arange(n) / 48000
    return (0.3 * np.sin(2 * np.pi * 110 * t) + 0.1 * np.sin(2 * np.pi * 330 * t)).astype("<f8")


# ---- the DSP: sp3t, flags, threads, reset ----------------------------------------------------------------------------

def test_sp3t_host_values_give_positions_0_1_2(tmp_path_factory):
    exe = driver_for(tmp_path_factory, "sp3t")
    r = run_driver(exe, "sp3t")
    assert r.returncode == 0, r.stderr[-1500:] + r.stdout[-500:]


def test_generated_cmake_sets_the_float_flags_and_no_arch(tmp_path):
    out, _ = emit(tmp_path, CIRCUITS / "ts9.schx", "FlagsTest")
    text = (out / "CMakeLists.txt").read_text(encoding="utf-8")
    assert "-ffp-contract=off" in text and "/fp:precise" in text, text[:2500]
    # Comments may say what is left out; only the commands count.
    commands = "\n".join(line.split("#", 1)[0] for line in text.splitlines())
    assert not re.search(r"-march|-mavx|-mfma|/arch:", commands), "the generated CMakeLists.txt selects an instruction set"


@pytest.mark.skipif(not LINUX, reason="TSan runs on Linux only (D-016)")
def test_parameters_set_from_a_second_thread_under_tsan(tmp_path_factory):
    exe = driver_for(tmp_path_factory, "ts9", sanitize="thread")
    r = run_driver(exe, "threads", wrap_tsan=True)
    assert r.returncode == 0 and "ThreadSanitizer" not in r.stderr, r.stderr[-3000:]


def test_reset_writes_the_current_host_values(tmp_path_factory):
    exe = driver_for(tmp_path_factory, "blues_breaker")
    r = run_driver(exe, "reset")
    assert r.returncode == 0, r.stderr[-1500:] + r.stdout[-500:]


def test_reset_test_fails_when_the_write_back_is_removed(tmp_path_factory):
    """The reset test is shown failing once with the value write-back removed from reset (PM5-01, AA-54, PM6-01); the transcript
    goes to artifacts/reset-writeback-removed.txt, which CI uploads."""
    exe = driver_for(tmp_path_factory, "blues_breaker", defines=("PD_TESTING", "PD_TEST_NO_WRITEBACK"))
    r = run_driver(exe, "reset")
    ARTIFACTS.mkdir(exist_ok=True)
    (ARTIFACTS / "reset-writeback-removed.txt").write_text(
        f"pd_dsp_tests reset, built with -DPD_TEST_NO_WRITEBACK (reset leaves the controls where they were)\nexit {r.returncode}\n{r.stderr}{r.stdout}",
        encoding="utf-8")
    assert r.returncode == 1 and "FAIL" in r.stderr, (r.returncode, r.stderr[-800:])


@pytest.mark.skipif(not LINUX, reason="ASan is run on Linux only (D-016)")
def test_reset_across_rates_under_asan(tmp_path_factory):
    exe = driver_for(tmp_path_factory, "ts9", sanitize="address")
    r = run_driver(exe, "asan")
    assert r.returncode == 0, r.stderr[-3000:]


# ---- two instances ---------------------------------------------------------------------------------------------------

INVENTORY = ROOT / "docs" / "export" / "ENGINE_INVENTORY.md"


def inventory_rows():
    """`| circuit | groups | ... |` rows under the 'Written for each circuit' heading of ENGINE_INVENTORY.md."""
    text = INVENTORY.read_text(encoding="utf-8")
    section = text.split("## Written for each circuit", 1)
    assert len(section) == 2, "ENGINE_INVENTORY.md has no 'Written for each circuit' section"
    rows = {}
    for line in section[1].splitlines():
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if len(cells) >= 2 and cells[0] in ("fuzz_face", "blues_breaker"):
            rows[cells[0]] = {g.strip() for g in cells[1].split(",") if g.strip()}
    return rows


@pytest.mark.parametrize("circuit", ["fuzz_face", "blues_breaker"])
def test_two_instances_share_nothing(circuit, tmp_path_factory):
    sanitize = "thread" if LINUX else None
    exe = driver_for(tmp_path_factory, circuit, sanitize=sanitize)
    r = run_driver(exe, "instances", wrap_tsan=LINUX)
    assert r.returncode == 0 and "ThreadSanitizer" not in r.stderr, r.stderr[-3000:] + r.stdout[-500:]
    line = next(l for l in r.stdout.splitlines() if l.startswith("writes "))
    counts = {k: int(v) for k, v in (item.split("=") for item in line.split()[1:])}
    written = {k for k, v in counts.items() if v > 0}
    expected = inventory_rows()[circuit]
    assert written == expected, f"{circuit}: written {sorted(written)} {counts}, ENGINE_INVENTORY.md lists {sorted(expected)}"


# ---- the harness: stereo, NaN ----------------------------------------------------------------------------------------

def harness_for(tmp_path_factory, circuit):
    key = (circuit, "harness")
    if key not in _binaries:
        out, _ = export_of(tmp_path_factory, circuit)
        folder = pathlib.Path(tmp_path_factory.mktemp("harness"))
        exe = folder / ("pd_engine_render.exe" if WINDOWS else "pd_engine_render")
        _binaries[key] = compile_cpp(out, [out / "harness" / "pd_engine_render.cpp", out / "src" / "Engine.cpp"], exe)
    return _binaries[key]


def test_stereo_dup_matches_the_mono_render(tmp_path, tmp_path_factory):
    exe = harness_for(tmp_path_factory, "ts9")
    signal48(0.5).tofile(tmp_path / "in.f64")
    for name, extra in (("mono", []), ("dup", ["--stereo-dup"])):
        r = subprocess.run([str(exe), "--in", str(tmp_path / "in.f64"), "--out", str(tmp_path / f"{name}.f64"), *extra],
                           capture_output=True, text=True, timeout=600)
        assert r.returncode == 0, r.stderr[-800:]
    assert rms_error_db(read_f64(tmp_path / "dup.f64"), read_f64(tmp_path / "mono.f64"), skip=0) <= -100.0


def test_nan_in_the_input_is_recovered_from(tmp_path, tmp_path_factory):
    exe = harness_for(tmp_path_factory, "ts9")
    x = signal48(1.0)
    x[10000] = np.nan
    x.tofile(tmp_path / "in.f64")
    r = subprocess.run([str(exe), "--in", str(tmp_path / "in.f64"), "--out", str(tmp_path / "out.f64")], capture_output=True, text=True, timeout=600)
    assert r.returncode == 6, (r.returncode, r.stderr[-800:])
    info = json.loads(r.stderr.strip().splitlines()[-1])
    assert info["recoveries"] >= 1, info
    y = read_f64(tmp_path / "out.f64")
    assert np.all(np.isfinite(y)), "the output holds non-finite samples after the recovery"
    block = 4096  # the harness's block: the output is finite again, and not silent, from the next block on
    assert np.max(np.abs(y[10000 + 2 * block:])) > 1e-3, "the engine did not recover"


# ---- the allocation count --------------------------------------------------------------------------------------------

def test_bench_allocates_nothing_after_warm_up(tmp_path_factory):
    out, _ = export_of(tmp_path_factory, "fuzz_face")
    folder = pathlib.Path(tmp_path_factory.mktemp("allocbench"))
    exe = folder / ("pd_engine_bench.exe" if WINDOWS else "pd_engine_bench")
    compile_cpp(out, [out / "harness" / "pd_engine_bench.cpp", out / "src" / "Engine.cpp"], exe, defines=("PD_BENCH_COUNT_NEW",))
    r = subprocess.run([str(exe), "--seconds", "2", "--block", "128", "--pot-sweep"], capture_output=True, text=True, timeout=900)
    assert r.returncode == 0, r.stdout[-500:] + r.stderr[-500:]
    result = json.loads(r.stdout.strip().splitlines()[-1])
    assert result["allocations"] == 0, result


# ---- builds through iPlug2 and pluginval -----------------------------------------------------------------------------

def rename_pots(source, replacements, target):
    text = pathlib.Path(source).read_text(encoding="utf-8")
    for old, new in replacements.items():
        assert text.count(f'Name="{old}"') >= 1, old
        text = text.replace(f'Name="{old}"', f'Name="{new}"')
    pathlib.Path(target).write_text(text, encoding="utf-8")
    return target


def test_long_nested_control_names_build_and_validate(tmp_path):
    short, long = "T" * 40, "B" * 100
    design = rename_pots(CIRCUITS / "tone_stacks.schx", {"Treble": short, "Bass": long}, tmp_path / "long_names.schx")
    out, manifest = emit(tmp_path, design, "LongNames")
    names = [p["name"] for p in manifest["parameters"]]
    assert f"X1/{short}" in names and f"X1/{long}" in names, names
    build_and_validate(out)


def test_design_without_controls_builds_and_validates(tmp_path):
    out, manifest = emit(tmp_path, CIRCUITS / "rc2.schx", "NoControls")
    assert manifest["parameters"] == []
    build_and_validate(out)


def test_control_name_with_ampersand_and_quote_builds(tmp_path):
    name = "Bass & Mid+'s"
    design = tmp_path / "special.xml.schx"
    text = (CIRCUITS / "fuzz_face.schx").read_text(encoding="utf-8")
    assert text.count('Name="Fuzz"') == 1
    design.write_text(text.replace('Name="Fuzz"', 'Name="Bass &amp; Mid+\'s"'), encoding="utf-8")
    out, manifest = emit(tmp_path, design, "SpecialName")
    assert name in [p["name"] for p in manifest["parameters"]], manifest["parameters"]
    build_and_validate(out)


def test_control_name_with_a_newline_is_refused(tmp_path):
    design = tmp_path / "newline.schx"
    text = (CIRCUITS / "fuzz_face.schx").read_text(encoding="utf-8")
    design.write_text(text.replace('Name="Fuzz"', 'Name="Fuzz&#10;Face"'), encoding="utf-8")
    r = pd("export", "emit", design, "--out", tmp_path / "out", "--name", "Newline")
    assert r.returncode == 4, (r.returncode, r.stdout[-400:], r.stderr[-400:])
    assert not (tmp_path / "out" / "src" / "Plugin.cpp").exists()


@pytest.mark.skipif(not WINDOWS, reason="the Visual Studio environment is a Windows matter (PM2-12)")
def test_build_finds_visual_studio_without_its_environment(tmp_path):
    out, _ = emit(tmp_path, CIRCUITS / "rc2.schx", "BareEnv")
    env = dict(os.environ)
    for name in list(env):
        if name.upper() in ("INCLUDE", "LIB", "LIBPATH", "VCINSTALLDIR", "VSINSTALLDIR", "VCTOOLSINSTALLDIR", "WINDOWSSDKDIR"):
            del env[name]
    env["PATH"] = os.pathsep.join(p for p in env["PATH"].split(os.pathsep) if "visual studio" not in p.lower() and "windows kits" not in p.lower())
    assert shutil.which("cl", path=env["PATH"]) is None, "cl is still reachable on the reduced PATH"
    build_and_validate(out, env=env)


# ---- the cache -------------------------------------------------------------------------------------------------------

def force_remove(path):
    def onerror(function, target, _info):
        os.chmod(target, stat.S_IWRITE)
        function(target)
    shutil.rmtree(path, onerror=onerror)


@pytest.fixture(scope="module")
def cache_runs(tmp_path_factory):
    work = tmp_path_factory.mktemp("cache")
    cache = work / "cache"
    out, _ = emit(work, CIRCUITS / "rc2.schx", "CacheTest")
    env = dict(os.environ, PD_CACHE_DIR=str(cache))
    runs = {}

    # 1. pd is killed (its process only, not git) while the fetch runs.
    proc = subprocess.Popen(pd_command() + ["export", "build", str(out)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    deadline = time.time() + 240
    while time.time() < deadline and proc.poll() is None and not (cache.exists() and list(cache.glob("tmp-*"))):
        time.sleep(0.2)
    runs["fetching_seen"] = bool(cache.exists() and list(cache.glob("tmp-*")))
    time.sleep(3)
    runs["killed_while_running"] = proc.poll() is None
    proc.kill()
    proc.wait()

    # 2. the next run completes the fetch and builds.
    runs["after_kill"] = pd("export", "build", out, env=env, timeout=3600)
    target = next(iter(cache.glob("iPlug2-*")), None)
    runs["target"] = target
    runs["inode"] = target.stat().st_ino if target else None

    # 3. and the one after that fetches nothing.
    runs["second"] = pd("export", "build", out, env=env, timeout=3600)
    runs["inode_after"] = target.stat().st_ino if target else None

    # 4. a partial cache (part of the SDK gone) is repaired.
    if target is not None:
        force_remove(target / "Dependencies" / "IPlug" / "VST3_SDK" / "base")
    runs["repaired"] = pd("export", "build", out, env=env, timeout=3600)
    runs["base_back"] = target is not None and (target / "Dependencies" / "IPlug" / "VST3_SDK" / "base" / "source" / "fobject.h").exists()
    return runs


def test_killing_pd_during_the_fetch_leaves_the_next_run_able_to_succeed(cache_runs):
    assert cache_runs["fetching_seen"], "the fetch never started"
    assert cache_runs["killed_while_running"], "pd had already finished before it was killed"
    r = cache_runs["after_kill"]
    assert r.returncode == 0 and r.json and r.json["vst3"].endswith(".vst3"), (r.returncode, r.stdout[-400:], r.stderr[-1500:])


def test_second_export_build_fetches_nothing(cache_runs):
    r = cache_runs["second"]
    assert r.returncode == 0, r.stderr[-1500:]
    assert "Using the cached iPlug2" in r.stderr and "Fetching iPlug2" not in r.stderr, r.stderr[-1500:]
    assert cache_runs["inode"] == cache_runs["inode_after"], "the cache folder was replaced"


def test_partial_cache_is_repaired(cache_runs):
    r = cache_runs["repaired"]
    assert r.returncode == 0, (r.stdout[-800:], r.stderr[-800:])
    assert "failed verification" in r.stderr and "Fetching iPlug2" in r.stderr, r.stderr[-1500:]
    assert cache_runs["base_back"], "the VST3 SDK's base folder is not back"


# ---- block capture ---------------------------------------------------------------------------------------------------

def test_replace_out_onto_an_existing_file_is_refused(tmp_path):
    existing = tmp_path / "parent.schx"
    existing.write_text("keep me", encoding="utf-8")
    r = pd("block", "capture", CIRCUITS / "rc2.schx", "--select", "R2,C2", "--name", "RcStage", "--out", tmp_path / "lib",
           "--replace-out", existing)
    assert r.returncode == 4, (r.returncode, r.stdout[-400:], r.stderr[-400:])
    assert existing.read_text(encoding="utf-8") == "keep me"


# ---- S-ADVERSARIAL: hostile parameter values at the plug-in boundary ---------------------------------------------------------

@pytest.mark.parametrize("circuit", ["ts9", "sp3t"])
def test_nan_infinite_and_huge_host_values_do_not_reach_the_engine(tmp_path_factory, circuit):
    """A host that sends NaN, infinity or 1e308 for a parameter (or a restored state that holds them) must leave the plug-in
    making finite, non-silent sound with no recovery; a NaN on a switch must not index the position table out of range."""
    exe = driver_for(tmp_path_factory, circuit)
    r = run_driver(exe, "hostile")
    assert r.returncode == 0, r.stderr[-1500:] + r.stdout[-500:]


@pytest.mark.parametrize("wipe", ["NaN", "Infinity", "-Infinity", "7", "-0.5"])
def test_pot_position_that_is_not_from_0_to_1_is_refused_by_export(tmp_path, wipe):
    """S-ADVERSARIAL: a saved pot position becomes the plug-in's default control value; NaN, infinity or a value outside 0..1
    must be refused as an input error (exit 4) before anything is solved or written."""
    design = tmp_path / "wipe.schx"
    text = (CIRCUITS / "fuzz_face.schx").read_text(encoding="utf-8")
    assert re.search(r'Wipe="[^"]*"', text)
    design.write_text(re.sub(r'Wipe="[^"]*"', f'Wipe="{wipe}"', text, count=1), encoding="utf-8")
    r = pd("export", "emit", design, "--out", tmp_path / "out", "--name", "WipeTest")
    assert r.returncode == 4, (r.returncode, r.stdout[-400:], r.stderr[-400:])
    assert "position" in (r.stdout + r.stderr), (r.stdout[-400:], r.stderr[-400:])
    assert not (tmp_path / "out" / "src").exists()
