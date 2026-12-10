"""SP04: runs the skill's make_blind_pairs.py on synthetic 48 kHz 24-bit sources (plucked-string bursts) and runs
T-070's assertions on the result: once as built (must pass), once with the key inverted (must fail), so the test can
both pass and fail (skill ci-gate-must-be-able-to-fail rule 7)."""
import base64, json, os, pathlib, subprocess, sys
import numpy as np, soundfile as sf
here = pathlib.Path(__file__).parent
ref, cand, out = here / 'ref', here / 'cand', here / 'bundle'
for d in (ref, cand): d.mkdir(exist_ok=True)
rng = np.random.default_rng(1)
fs = 48000
for k in range(12):
    t = np.arange(int(2.0 * fs)) / fs
    f0 = 82.41 * 2 ** (k / 12)
    env = np.exp(-t * 3)
    x = 0.4 * env * sum(np.sin(2 * np.pi * f0 * h * t) / h for h in range(1, 8))
    y = np.tanh(3 * x) / 3 + 1e-3 * rng.standard_normal(len(t))   # a different candidate
    sf.write(ref / f'item{k:02d}.wav', x, fs, subtype='PCM_24')
    sf.write(cand / f'item{k:02d}.wav', y, fs, subtype='PCM_24')
script = '/home/claude/qualitycoding/skills/skills/audio-blind-listening-validation/scripts/make_blind_pairs.py'
r = subprocess.run([sys.executable, script, '--ref', str(ref), '--cand', str(cand), '--out', str(out), '--seed', '7', '--fs', '48000'], capture_output=True, text=True)
print('make_blind_pairs exit', r.returncode, r.stdout.strip(), r.stderr.strip()[-300:])
(out / 'SHEET.md').write_text('# Listening sheet\n\nFor each pair write A or B.\n')
env = dict(os.environ, LISTEN_BUNDLE=str(out), LISTEN_SOURCES=str(ref))
t = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '/home/claude/pedal-designer/tests/test_listen_bundle.py'], capture_output=True, text=True, env=env, cwd='/home/claude/pedal-designer/tests')
print('as built:', t.stdout.strip().splitlines()[-1])
key = json.loads(base64.b64decode((out / 'key.json.b64').read_text()))
(out / 'key.json.b64').write_text(base64.b64encode(json.dumps({k: 'B' if v == 'A' else 'A' for k, v in key.items()}).encode()).decode())
t = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '/home/claude/pedal-designer/tests/test_listen_bundle.py'], capture_output=True, text=True, env=env, cwd='/home/claude/pedal-designer/tests')
print('key inverted:', t.stdout.strip().splitlines()[-1])
