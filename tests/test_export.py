# FROZEN — DO NOT MODIFY (plan/PLAN.md, HANDOFF.md "The frozen suite")
"""Per-design VST3 export (D-003, D-004, D-008; A-005, A-006, A-008, A-009)."""
import hashlib, json, os, pathlib, re, shutil, subprocess, sys
import numpy as np
import pytest
from conftest import CIRCUITS, REFS, pd, pd_ok, read_f64, render, rms_error_db, make_test_input

PARITY_DB = -100.0      # unmeasured default (lesson L-20261009T234100Z); a miss halts at G-005 (plan/DECISIONS.md)
ACCURACY_DB = -80.0     # as T-010/T-011, derived in spike SP02
CXX = os.environ.get('CXX', 'g++')

def emit(tmp_path, circuit, name='TestPedal'):
    out = tmp_path / f'export_{circuit}'
    j = pd_ok('export', 'emit', CIRCUITS / f'{circuit}.schx', '--out', out, '--name', name)
    return out, j

def build_harness(out):
    """Compiles the generated engine and the headless harness with the C++ compiler directly (no iPlug2)."""
    exe = out / ('pd_engine_render.exe' if sys.platform == 'win32' else 'pd_engine_render')
    if CXX == 'cl':
        cmd = ['cl', '/nologo', '/std:c++17', '/O2', '/W4', '/WX', '/EHsc', f'/I{out / "src"}',
               str(out / 'harness' / 'pd_engine_render.cpp'), str(out / 'src' / 'Engine.cpp'), f'/Fe{exe}']
    else:
        cmd = [CXX, '-std=c++17', '-O2', '-Wall', '-Wextra', '-Werror', '-I', str(out / 'src'),
               str(out / 'harness' / 'pd_engine_render.cpp'), str(out / 'src' / 'Engine.cpp'), '-o', str(exe)]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=out)
    assert r.returncode == 0, f'compile failed: {r.stdout[-1500:]} {r.stderr[-1500:]}'
    return exe

def run_harness(exe, inp, outp, *params):
    r = subprocess.run([str(exe), '--in', str(inp), '--out', str(outp), *params], capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stderr[-800:]
    return read_f64(outp)

def test_T020_manifest_has_static_named_parameters(tmp_path):
    """T-020: the manifest lists one parameter per control, named as `pd controls` names them, ids 0..n-1,
    pots with steps 0 and switches with positions-1 steps, defaults at the schematic positions (D-004)."""
    out, j = emit(tmp_path, 'tone_stacks')
    ctl = pd_ok('controls', CIRCUITS / 'tone_stacks.schx')
    want = [p['name'] for p in ctl['pots']] + [s['name'] for s in ctl['switches']]
    params = j['parameters']
    assert [p['name'] for p in params] == want, (params, want)
    assert [p['id'] for p in params] == list(range(len(want)))
    assert all(p['kind'] == 'pot' and p['steps'] == 0 and abs(p['default'] - 0.5) < 1e-12 for p in params), params
    assert (j['oversample'], j['iteration_cap'], j['resampling']) == (8, 8, 'linear'), j
    assert j['rates'] == [44100, 48000, 88200, 96000], j
    on_disk = json.loads((out / 'export.json').read_text(encoding='utf-8'))
    assert on_disk == j
    for f in ('CMakeLists.txt', 'src/Engine.hpp', 'src/Engine.cpp', 'src/pd_runtime.hpp', 'src/Plugin.hpp',
              'src/Plugin.cpp', 'config.h', 'harness/pd_engine_render.cpp', 'NOTICE.txt'):
        assert (out / f).is_file() and (out / f).stat().st_size > 0, f
    notice = (out / 'NOTICE.txt').read_text(encoding='utf-8')
    for party in ('iPlug2', 'Steinberg', 'SpiceForge'):
        assert party in notice, party

def test_T021_generated_engine_compiles_warning_free(tmp_path):
    """T-021: the generated engine and harness compile with warnings as errors (lesson
    L-20261009T120007Z: emitted literals must be valid)."""
    for c in ('clipper', 'rc2', 'ts9'):
        out, _ = emit(tmp_path, c)
        build_harness(out)

@pytest.mark.parametrize('circuit,params,pd_args', [
    ('clipper', [], []),
    ('rc2', [], []),
    ('ts9', ['--param-at', '0.125:0=1'], None),
    ('tone_stacks', ['--param-at', '0.1:0=0', '--param-at', '0.2:4=1'], None),
])
def test_T022_cpp_engine_matches_csharp_engine(circuit, params, pd_args, tmp_path, input48):
    """T-022: the exported C++ engine reproduces `pd render` (the C# compiled engine) to PARITY_DB, with control
    automation mapped by parameter id to the control name (D-003)."""
    out, j = emit(tmp_path, circuit)
    exe = build_harness(out)
    y_cpp = run_harness(exe, input48, tmp_path / 'cpp.f64', *params)
    if pd_args is None:
        names = {p['id']: p['name'] for p in j['parameters']}
        pd_args = []
        for k in range(0, len(params), 2):
            when, rest = params[k + 1].split(':')
            pid, val = rest.split('=')
            pd_args += ['--pot-at', f'{when}:{names[int(pid)]}={val}']
    render(CIRCUITS / f'{circuit}.schx', input48, tmp_path / 'cs.f64', *pd_args)
    err = rms_error_db(y_cpp, read_f64(tmp_path / 'cs.f64'))
    assert err <= PARITY_DB, f'{circuit}: C++ vs C# {err:.1f} dB'

@pytest.mark.parametrize('name', ['clipper', 'rc2'])
def test_T023_cpp_engine_matches_ngspice(name, tmp_path, input48):
    """T-023: the exported engine meets the same ngspice references as the live engine (D-011)."""
    out, _ = emit(tmp_path, name)
    exe = build_harness(out)
    y = run_harness(exe, input48, tmp_path / 'y.f64')
    err = rms_error_db(y, read_f64(REFS / f'{name}_ref_48k.f64'))
    assert err <= ACCURACY_DB, f'{name}: {err:.1f} dB'

def test_T024_vst3_builds_and_validates(tmp_path):
    """T-024: `pd export build` produces a VST3 bundle that pluginval v1.0.4 validates at strictness 5 with at
    least one test run (its scan found the plug-in) (D-004, D-008). Needs PLUGINVAL
    (path to the pluginval executable) and IPLUG2_DIR (an iPlug2 checkout at the pinned commit with the VST3 SDK)."""
    pluginval = os.environ.get('PLUGINVAL')
    iplug2 = os.environ.get('IPLUG2_DIR')
    assert pluginval and iplug2, 'PLUGINVAL and IPLUG2_DIR must be set (plan/PLAN.md S-004)'
    out, j = emit(tmp_path, 'ts9', name='TS9Export')
    b = pd_ok('export', 'build', out, '--iplug2', iplug2, timeout=3600)
    vst3 = pathlib.Path(b['vst3'])
    assert vst3.exists() and vst3.suffix == '.vst3', b
    r = subprocess.run([pluginval, '--strictness-level', '5', '--timeout-ms', '120000', '--validate', str(vst3)],
                       capture_output=True, text=True, timeout=1800)
    log = r.stdout + r.stderr
    assert r.returncode == 0, log[-3000:]
    # Strings printed by pluginval v1.0.4 itself: Source/PluginTests.cpp:107 and Source/Validator.cpp:206.
    assert 'Num plugins found: 1' in log, 'pluginval did not scan the plug-in: ' + log[-1500:]
    assert 'SUCCESS' in log and 'FAILURE' not in log, log[-3000:]

def test_T025_missing_toolchain_reported(tmp_path):
    """T-025: with cmake and the compiler unreachable on PATH, `pd export build` exits 5 and lists what is missing
    (A-009, D-008), building nothing."""
    out, _ = emit(tmp_path, 'rc2')
    env = dict(os.environ)
    empty = tmp_path / 'emptybin'
    empty.mkdir()
    env['PATH'] = str(empty)
    if sys.platform == 'win32':  # D-008 finds vswhere under %ProgramFiles(x86)%; hide it too (pre-mortem PM2-11)
        env['ProgramFiles(x86)'] = str(empty)
        env['ProgramFiles'] = str(empty)
    r = pd('export', 'build', out, env=env)
    assert r.returncode == 5, (r.returncode, r.stdout, r.stderr[-400:])
    assert r.json['error'] == 'toolchain-missing' and 'cmake' in r.json['missing'], r.json
    assert not any(p.suffix == '.vst3' for p in out.rglob('*')), 'a bundle was produced'

@pytest.mark.parametrize('name', ['../evil', 'a;rm -rf x', '', 'x' * 49, 'name"quote', '1starts-with-digit'])
def test_T026_hostile_export_names_refused(name, tmp_path):
    """T-026 (security, A-017): names outside ^[A-Za-z][A-Za-z0-9 _-]{0,47}$ are refused with exit 4 and nothing
    is written (D-008)."""
    out = tmp_path / 'out'
    r = pd('export', 'emit', CIRCUITS / 'rc2.schx', '--out', out, '--name', name)
    assert r.returncode == 4, (name, r.returncode, r.stdout[-300:])
    assert not out.exists() or not any(out.iterdir())
    assert sorted(p.name for p in tmp_path.iterdir()) in (['out'], []), list(tmp_path.iterdir())

def test_T027_export_refuses_non_empty_out_dir(tmp_path):
    """T-027 (data integrity): `--out` naming a directory that already holds files is refused with exit 4 and the
    files are untouched (D-008)."""
    out = tmp_path / 'out'
    out.mkdir()
    (out / 'keep.txt').write_text('mine')
    r = pd('export', 'emit', CIRCUITS / 'rc2.schx', '--out', out, '--name', 'Ok')
    assert r.returncode == 4, r.stdout
    assert sorted(p.name for p in out.iterdir()) == ['keep.txt'] and (out / 'keep.txt').read_text() == 'mine'

def test_T028_plugin_declares_manifest_parameters(tmp_path):
    """T-028: the generated plug-in source declares exactly the manifest's parameters: Plugin.hpp holds
    `constexpr int kNumParams = <n>;` and Plugin.cpp names each parameter with its control name (D-004)."""
    out, j = emit(tmp_path, 'tone_stacks')
    hpp = (out / 'src' / 'Plugin.hpp').read_text(encoding='utf-8')
    cpp = (out / 'src' / 'Plugin.cpp').read_text(encoding='utf-8')
    assert f'constexpr int kNumParams = {len(j["parameters"])};' in hpp
    for p in j['parameters']:
        assert json.dumps(p['name']) in cpp, p['name']

@pytest.mark.parametrize('rate', [44100, 88200, 96000])
def test_T029_cpp_engine_matches_at_other_rates(rate, tmp_path):
    """T-029: the exported engine reproduces `pd render` at host rates other than 48 kHz (D-003 per-rate engines;
    pre-mortem PM-01): both run with --rate on the same input synthesised at that rate."""
    inp = make_test_input(rate, tmp_path / 'in.f64')
    out, _ = emit(tmp_path, 'ts9')
    exe = build_harness(out)
    y_cpp = run_harness(exe, inp, tmp_path / 'cpp.f64', '--rate', str(rate))
    j = render(CIRCUITS / 'ts9.schx', inp, tmp_path / 'cs.f64', '--rate', str(rate))
    assert j['sample_rate'] == rate, j
    err = rms_error_db(y_cpp, read_f64(tmp_path / 'cs.f64'), skip=int(rate / 100))
    assert err <= PARITY_DB, f'ts9 at {rate}: {err:.1f} dB'

@pytest.mark.parametrize('rate', [44100, 96000])
def test_T029_both_engines_match_ngspice_at_other_rates(rate, tmp_path):
    """T-029 (independent part, pre-mortem PM2-04): at 44.1 and 96 kHz, `pd render --rate` and the exported engine
    each meet the ngspice reference for rc2 made at that rate (fixtures/make_refs.py), so a rate defect shared by both
    engines fails."""
    inp = make_test_input(rate, tmp_path / 'in.f64')
    ref = read_f64(REFS / f'rc2_ref_{rate // 1000}k.f64')
    render(CIRCUITS / 'rc2.schx', inp, tmp_path / 'cs.f64', '--rate', str(rate))
    err_cs = rms_error_db(read_f64(tmp_path / 'cs.f64'), ref, skip=int(rate / 100))
    out, _ = emit(tmp_path, 'rc2')
    exe = build_harness(out)
    err_cpp = rms_error_db(run_harness(exe, inp, tmp_path / 'cpp.f64', '--rate', str(rate)), ref, skip=int(rate / 100))
    assert err_cs <= ACCURACY_DB and err_cpp <= ACCURACY_DB, f'rc2 at {rate}: C# {err_cs:.1f} dB, C++ {err_cpp:.1f} dB'

@pytest.mark.parametrize('circuit,cpp,cs', [
    # pots at mid-travel, where tapers differ (ts9_log's Level pot is logarithmic; pre-mortem PM2-09 replaced the
    # Fuzz Face, which caps Newton steps heavily at cap 8)
    ('ts9_log', ['--param', '{Level}=0.13', '--param', '{Drive}=0.71'], None),
    ('ts9_log', ['--param', '{Level}=0.37', '--param-at', '0.1:{Level}=0.2'], None),
    # a three-throw switch moved through every position
    ('sp3t', ['--param-at', '0.06:0=1', '--param-at', '0.12:0=2', '--param-at', '0.18:0=0'], None),
    # ganged switches (group Bypass) and pots of the Blues Breaker
    ('blues_breaker', ['--param-at', '0.1:{Bypass}=0', '--param', '0=0.6'], None),
    # the plug-in's 5 ms pot ramp
    ('ts9', ['--ramp-ms', '5', '--param-at', '0.125:0=0.8'], ['--pot-ramp', '5']),
])
def test_T032_control_layer_parity(circuit, cpp, cs, tmp_path, input48):
    """T-032: the exported control layer (tapers at mid-travel, switch positions, ganged groups, ramps) matches
    `pd render` (D-003 item 2; pre-mortem PM-04). Harness switch values are positions; pot values are wiper
    positions. `{Name}` is replaced by the id of the parameter of that name from the manifest. The harness takes plain values and
    passes them through the plug-in's own host-value conversion (D-003 pd_plugin_dsp.hpp)."""
    out, j = emit(tmp_path, circuit)
    ids = {p['name']: p['id'] for p in j['parameters']}
    names = {p['id']: p['name'] for p in j['parameters']}
    kinds = {p['id']: p['kind'] for p in j['parameters']}
    cpp = [re.sub(r'\{(\w+)\}', lambda m: str(ids[m.group(1)]), a) for a in cpp]
    exe = build_harness(out)
    y_cpp = run_harness(exe, input48, tmp_path / 'cpp.f64', *cpp)
    pd_args = list(cs or [])
    k = 0
    while k < len(cpp):
        flag = cpp[k]
        if flag == '--ramp-ms':
            k += 2
            continue
        val = cpp[k + 1]
        when, rest = (val.split(':') if flag == '--param-at' else (None, val))
        pid, v = rest.split('=')
        name, kind = names[int(pid)], kinds[int(pid)]
        opt = ('--pot' if kind == 'pot' else '--switch') + ('-at' if when else '')
        pd_args += [opt, (f'{when}:' if when else '') + f'{name}={v}']
        k += 2
    render(CIRCUITS / f'{circuit}.schx', input48, tmp_path / 'cs.f64', *pd_args)
    err = rms_error_db(y_cpp, read_f64(tmp_path / 'cs.f64'))
    assert err <= PARITY_DB, f'{circuit} {cpp}: {err:.1f} dB'

def expected_plugin_id(manifest):
    """D-008: SHA-256 (hex) of the UTF-8 text 'name' + newline, then one line 'name<TAB>kind<TAB>steps' + newline per
    parameter in id order."""
    text = manifest['name'] + '\n' + ''.join(f"{p['name']}\t{p['kind']}\t{p['steps']}\n" for p in manifest['parameters'])
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def four_char_code(hex_id):
    """D-008: the first 4 characters of the base-62 form (0-9A-Za-z, most significant digit first) of the hash."""
    alphabet = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
    n, digits = int(hex_id, 16), ''
    while n:
        n, r = divmod(n, 62)
        digits = alphabet[r] + digits
    return digits[:4]

def test_T033_plugin_id_follows_name_and_layout(tmp_path):
    """T-033: the plug-in ID is derived from the name and the ordered parameter layout exactly as D-008 states, and
    the generated config.h carries its four-character code, so exports with different layouts are different VST3
    plug-ins (pre-mortem PM-05, PM2-06)."""
    a = pd_ok('export', 'emit', CIRCUITS / 'ts9.schx', '--out', tmp_path / 'a', '--name', 'Same')
    b = pd_ok('export', 'emit', CIRCUITS / 'ts9.schx', '--out', tmp_path / 'b', '--name', 'Same')
    c = pd_ok('export', 'emit', CIRCUITS / 'fuzz_face.schx', '--out', tmp_path / 'c', '--name', 'Same')
    for m in (a, b, c):
        assert m['plugin_id'] == expected_plugin_id(m), m
    assert a['plugin_id'] == b['plugin_id'] and a['plugin_id'] != c['plugin_id']
    for m, d in ((a, 'a'), (c, 'c')):
        cfg = (tmp_path / d / 'config.h').read_text(encoding='utf-8')
        assert re.search(r"#define\s+PLUG_UNIQUE_ID\s+'" + re.escape(four_char_code(m['plugin_id'])) + "'", cfg), cfg[:2000]
        assert re.search(r"#define\s+PLUG_MFR_ID\s+'QcPd'", cfg)
