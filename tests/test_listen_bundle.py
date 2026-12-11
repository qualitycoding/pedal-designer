# FROZEN — DO NOT MODIFY (plan/PLAN.md, HANDOFF.md "The frozen suite")
"""Listening bundle integrity (S-LISTEN; Critical lesson L-20261106T010000Z): each reference-side clip must
correlate with its independently decoded source, and the listener's sheet must carry no side information. Needs
LISTEN_BUNDLE (the bundle directory written in S-LISTEN by the skill's make_blind_pairs.py) and LISTEN_SOURCES (the directory of
full-length reference renders it was cut from) and LISTEN_CANDIDATES (the candidate renders). Amended after
pre-mortem PM-02: with candidates within -80 dB of the references, correlation alone cannot tell the sides apart, so
the reference-side clip must also fit the reference stem to -110 dB and at least 6 dB better than the candidate
stem, unless the two stems differ by -115 dB or less (pre-mortem PM2-08: thresholds checked at gaps of -80 to -117 dB)."""
import json, os, pathlib, wave
import numpy as np

def read_wav(p):
    with wave.open(str(p), 'rb') as w:
        n, ch, sw, fs = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
        raw = w.readframes(n)
    assert sw == 3, f'{p.name}: expected 24-bit'
    b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
    x = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16))
    x = np.where(x >= 1 << 23, x - (1 << 24), x).astype(np.float64) / (1 << 23)
    return x.reshape(-1, ch).mean(axis=1), fs

def best_correlation(clip, src):
    """Largest normalised correlation of `clip` against any equal-length stretch of `src` (FFT search for the
    offset, then the exact normalised correlation at the best three candidate offsets)."""
    n = len(clip)
    assert len(src) >= n, 'source shorter than clip'
    c = clip - clip.mean()
    size = 1 << int(np.ceil(np.log2(len(src) + n)))
    xc = np.fft.irfft(np.fft.rfft(src, size) * np.conj(np.fft.rfft(c, size)), size)[:len(src) - n + 1]
    best = 0.0
    for off in np.argsort(np.abs(xc))[-3:]:
        s = src[off:off + n] - src[off:off + n].mean()
        den = np.linalg.norm(c) * np.linalg.norm(s)
        if den > 0:
            best = max(best, float(np.dot(c, s) / den))
    return best

def fit_residual_db(clip, src):
    """Residual of the best least-squares fit of `clip` by a scaled, DC-shifted, time-offset stretch of `src` (offset found as in
    best_correlation), relative to the clip, in dB, over the clip without its first and last 1000 samples."""
    n = len(clip)
    c = clip - clip.mean()
    size = 1 << int(np.ceil(np.log2(len(src) + n)))
    xc = np.fft.irfft(np.fft.rfft(src, size) * np.conj(np.fft.rfft(c, size)), size)[:len(src) - n + 1]
    best = 0.0
    edge = 1000  # beyond make_blind_pairs.py's 10 ms fades at 48 kHz, which no scaled stretch of the stem can fit
    for off in np.argsort(np.abs(xc))[-3:]:
        s = src[off:off + n] - src[off:off + n].mean()
        ci, si = c[edge:n - edge], s[edge:n - edge]
        A = np.stack([si, np.ones_like(si)], axis=1)  # scale and DC offset (the fades shift each clip's mean)
        coef, *_ = np.linalg.lstsq(A, ci, rcond=None)
        r = np.linalg.norm(ci - A @ coef) / max(np.linalg.norm(ci - ci.mean()), 1e-300)
        best = r if best == 0.0 else min(best, r)
    return 20 * np.log10(max(best, 1e-12))

def test_T070_bundle_references_match_sources():
    """T-070: for every pair written by the skill's make_blind_pairs.py (pair-NN-A.wav, pair-NN-B.wav,
    key.json.b64, sources.json.b64), the clip the sealed key marks as the reference correlates >= 0.99 with a
    stretch of its source render <stem>.wav, and the listener's SHEET.md holds no side assignment."""
    assert os.environ.get('LISTEN_BUNDLE') and os.environ.get('LISTEN_SOURCES') and os.environ.get('LISTEN_CANDIDATES'), \
        'LISTEN_BUNDLE, LISTEN_SOURCES and LISTEN_CANDIDATES must be set (S-LISTEN)'
    bundle = pathlib.Path(os.environ['LISTEN_BUNDLE']); sources = pathlib.Path(os.environ['LISTEN_SOURCES'])
    cands = pathlib.Path(os.environ['LISTEN_CANDIDATES'])
    import base64, re
    key_text = (bundle / 'key.json.b64').read_text().strip()
    key = json.loads(base64.b64decode(key_text).decode())
    stems = json.loads(base64.b64decode((bundle / 'sources.json.b64').read_text().strip()).decode())
    assert len(key) == 12 and sorted(key) == sorted(stems), (key, stems)
    sheet = (bundle / 'SHEET.md').read_text(encoding='utf-8')
    assert key_text not in sheet and not re.search(r'(?i)reference\s*(is|=|:)\s*[AB]\b', sheet), 'sheet leaks the key'
    for name, side in sorted(key.items()):
        clip, fs = read_wav(bundle / f'{name}-{side}.wav')
        src, fs2 = read_wav(sources / f'{stems[name]}.wav')
        assert fs == fs2 == 48000, (fs, fs2)
        r = best_correlation(clip, src)
        assert r >= 0.99, (name, r)
        cand, _ = read_wav(cands / f'{stems[name]}.wav')
        gap = fit_residual_db(cand[:len(src)], src)
        if gap <= -115.0:
            continue  # stems identical at 24 bits: the sides cannot differ, so the key cannot matter
        to_ref, to_cand = fit_residual_db(clip, src), fit_residual_db(clip, cand)
        assert to_ref <= -110.0 and to_cand - to_ref >= 6.0, (name, 'gap', gap, 'reference-side clip fits the reference stem', to_ref, 'dB, the candidate stem', to_cand, 'dB')
