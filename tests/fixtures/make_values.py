# FROZEN — DO NOT MODIFY (plan/PLAN.md, HANDOFF.md "The frozen suite")
"""Independent oracle for D-005 (RKM and SI value entry): computes the expected value of every case in
values_cases.json and writes values_expected.json. Run from this directory: python make_values.py.
The oracle is written from D-005's text, not from the implementation."""
import json, re
MULT = {'p': 1e-12, 'n': 1e-9, 'u': 1e-6, 'µ': 1e-6, 'μ': 1e-6, 'm': 1e-3, 'R': 1.0, 'r': 1.0,
        'k': 1e3, 'K': 1e3, 'M': 1e6, 'G': 1e9}
UNIT_SUFFIX = {'ohm': ('Ω', 'ohm', 'Ohm', 'OHM', 'ohms'), 'F': ('F',), 'H': ('H',), 'V': ('V',), 'A': ('A',)}
def rkm(text, unit):
    s = text.strip()
    for suf in sorted(UNIT_SUFFIX[unit], key=len, reverse=True):
        if s.lower().endswith(suf.lower()) if unit == 'ohm' else s.endswith(suf):
            s = s[:-len(suf)].strip(); break
    m = re.fullmatch(r'([0-9]*)([pnuµμmRrkKMG])([0-9]+)', s) or re.fullmatch(r'([0-9]+)([pnuµμmRrkKMG])()', s)
    if not m:
        return None
    whole, letter, frac = m.groups()
    if letter in 'Rr' and unit != 'ohm':
        return None
    return float(f'{whole or "0"}.{frac or "0"}') * MULT[letter]
cases = json.load(open('values_cases.json', encoding='utf-8'))
out = []
for c in cases['rkm']:
    v = rkm(c['text'], c['unit'])
    assert v is not None, c
    out.append({'text': c['text'], 'unit': c['unit'], 'value': v})
for c in cases['refused']:
    assert rkm(c['text'], c['unit']) is None or c.get('reason') in ('negative', 'wrong-unit'), c
json.dump({'rkm': out, 'refused': cases['refused'], 'si': cases['si']}, open('values_expected.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out), 'rkm cases;', len(cases['refused']), 'refused;', len(cases['si']), 'si')
