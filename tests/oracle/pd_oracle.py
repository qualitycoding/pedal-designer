# FROZEN — DO NOT MODIFY (plan/PLAN.md, HANDOFF.md "The frozen suite")
"""Independent oracle for part of the `pd` interface, used at planning time to show that tests T-001 to T-003 and
T-010/T-011 can pass (frozen-test-integrity rule 3). Implements `value parse` (from D-005's text) and `render` for
the two fixture circuits clipper.schx and rc2.schx only (own BDF2 + Newton model with LinearOversampler semantics,
as spike SP02). Everything else exits 3."""
import json, math, pathlib, re, sys
import numpy as np
MULT = {'p': 1e-12, 'n': 1e-9, 'u': 1e-6, 'µ': 1e-6, 'μ': 1e-6, 'm': 1e-3, 'R': 1.0, 'r': 1.0, 'k': 1e3, 'K': 1e3, 'M': 1e6, 'G': 1e9}
SI = {'p': 1e-12, 'n': 1e-9, 'u': 1e-6, 'µ': 1e-6, 'μ': 1e-6, 'm': 1e-3, 'k': 1e3, 'M': 1e6, 'G': 1e9}
SYM = {'ohm': 'Ω', 'F': 'F', 'H': 'H', 'V': 'V', 'A': 'A'}
def out(obj, code=0):
    json.dump(obj, sys.stdout, ensure_ascii=False); sys.exit(code)
def strip_unit(s, unit):
    for suf in (['Ω', 'ohms', 'ohm'] if unit == 'ohm' else [SYM[unit]]):
        if s.lower().endswith(suf.lower()):
            return s[:-len(suf)].strip()
    return s
def parse(text, unit):
    s = strip_unit(text.strip(), unit)
    if not s:
        return None
    m = re.fullmatch(r'([0-9]*)([pnuµμmRrkKMG])([0-9]+)', s) or re.fullmatch(r'([0-9]+)([pnuµμmRrkKMG])()', s)
    if m:
        whole, letter, frac = m.groups()
        if letter in 'Rr' and unit != 'ohm':
            return None
        v = float(f'{whole or "0"}.{frac or "0"}') * MULT[letter]
    else:
        m = re.fullmatch(r'([0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?)\s*([pnuµμmkMG]?)', s)
        if not m:
            return None
        v = float(m.group(1)) * SI.get(m.group(2), 1.0)
    return v if math.isfinite(v) and v >= 0 else None
def canonical(v, unit):
    for p, f in (('G', 1e9), ('M', 1e6), ('k', 1e3), ('', 1.0), ('m', 1e-3), ('µ', 1e-6), ('n', 1e-9), ('p', 1e-12)):
        if v >= f or p == 'p':
            return f'{v / f:.6g} {p}{SYM[unit]}'
def render(schematic, inp, outp, oversample=8, rate=48000):
    x = np.fromfile(inp, dtype='<f8'); n = len(x); F = oversample; h = 1 / (rate * F)
    xs = np.empty(n * F); prev = 0.0
    for k in range(n):
        for j in range(F):
            xs[k * F + j] = prev + (x[k] - prev) * (j + 1) / F
        prev = x[k]
    y = np.empty(n * F); name = pathlib.Path(schematic).stem
    if name == 'clipper':
        IS, VT, d = 1e-12, 25.35e-3, 0.0
        for s, vin in enumerate(xs):
            for _ in range(60):
                f = (vin - d) / 200 - 2 * IS * math.sinh(d / VT); df = -1 / 200 - 2 * IS * math.cosh(d / VT) / VT
                dd = f / df; d -= dd
                if abs(dd) < 1e-15: break
            y[s] = vin - 100 * (vin - d) / 200
    elif name == 'rc2':
        R, C = 100.0, 10e-6
        A = np.array([[-2 / (R * C), 1 / (R * C)], [1 / (R * C), -1 / (R * C)]]); B = np.array([1 / (R * C), 0.0])
        I = np.eye(2); y1 = np.zeros(2); y2 = np.zeros(2)
        M1 = np.linalg.inv(I - h * A); M2 = np.linalg.inv(1.5 * I - h * A)
        for s, vin in enumerate(xs):
            v = M1 @ (y1 + h * B * vin) if s == 0 else M2 @ (2 * y1 - 0.5 * y2 + h * B * vin)
            y2, y1 = y1, v; y[s] = v[1]
    else:
        out({'error': 'oracle renders only clipper and rc2'}, 3)
    y.reshape(n, F).mean(axis=1).astype('<f8').tofile(outp)
    out({'samples': n, 'sample_rate': rate, 'capped_steps': 0})
a = sys.argv[1:]
if a[:2] == ['value', 'parse']:
    text, unit = a[2], a[a.index('--unit') + 1]
    v = parse(text, unit)
    if v is None:
        out({'error': f'cannot read {text!r} as a value in {unit}'}, 4)
    out({'input': text, 'value': v, 'unit': unit, 'canonical': canonical(v, unit)})
if a[:1] == ['render']:
    render(a[1], a[a.index('--in') + 1], a[a.index('--out') + 1], int(a[a.index('--oversample') + 1]) if '--oversample' in a else 8,
           int(a[a.index('--rate') + 1]) if '--rate' in a else 48000)
out({'error': 'not implemented in the oracle'}, 3)
