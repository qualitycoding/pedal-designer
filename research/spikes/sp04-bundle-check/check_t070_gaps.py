"""SP04c (pre-mortem PM2-08): the amended T-070 on bundles whose candidates differ from the references by -80, -100,
-110 and -117 dB: it must pass as built at every gap and fail with the key inverted wherever the stems differ by
more than -115 dB (at smaller gaps the side check is skipped by design, since the clips are identical at 24 bits)."""
import base64, json, os, pathlib, shutil, subprocess, sys
import numpy as np, soundfile as sf
here = pathlib.Path(__file__).parent
script = '/home/claude/qualitycoding/skills/skills/audio-blind-listening-validation/scripts/make_blind_pairs.py'
for gap_db in (-80, -100, -110, -117):
    ref, cand, out = here / 'ref', here / 'cand', here / 'bundle'
    for d in (ref, cand, out): shutil.rmtree(d, ignore_errors=True)
    ref.mkdir(); cand.mkdir()
    rng = np.random.default_rng(3); fs = 48000
    for k in range(12):
        t = np.arange(int(2.0 * fs)) / fs
        f0 = 82.41 * 2 ** (k / 12)
        x = 0.1 * np.exp(-t * 3) * sum(np.sin(2 * np.pi * f0 * h * t) / h for h in range(1, 8))
        d = rng.standard_normal(len(t)); d *= np.sqrt(np.mean(x ** 2)) * 10 ** (gap_db / 20) / np.sqrt(np.mean(d ** 2))
        sf.write(ref / f'item{k:02d}.wav', x, fs, subtype='PCM_24'); sf.write(cand / f'item{k:02d}.wav', x + d, fs, subtype='PCM_24')
    subprocess.run([sys.executable, script, '--ref', str(ref), '--cand', str(cand), '--out', str(out), '--seed', '7', '--fs', '48000'], check=True, capture_output=True)
    (out / 'SHEET.md').write_text('# Listening sheet\n\nFor each pair write A or B.\n')
    env = dict(os.environ, LISTEN_BUNDLE=str(out), LISTEN_SOURCES=str(ref), LISTEN_CANDIDATES=str(cand), PYTHONDONTWRITEBYTECODE='1')
    run = lambda: subprocess.run([sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', 'test_listen_bundle.py'], capture_output=True, text=True, env=env, cwd='/home/claude/pedal-designer/tests').stdout.strip().splitlines()[-1]
    built = run()
    key = json.loads(base64.b64decode((out / 'key.json.b64').read_text()))
    (out / 'key.json.b64').write_text(base64.b64encode(json.dumps({k: 'B' if v == 'A' else 'A' for k, v in key.items()}).encode()).decode())
    print(f'gap {gap_db:5d} dB: as built: {built}; key inverted: {run()}')
    for d in (ref, cand, out): shutil.rmtree(d, ignore_errors=True)
