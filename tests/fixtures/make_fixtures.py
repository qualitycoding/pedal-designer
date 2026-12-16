# FROZEN — DO NOT MODIFY (plan/PLAN.md, HANDOFF.md "The frozen suite")
"""Derives the pre-flight fixture schematics from the copied LiveSPICE test circuits (see ATTRIBUTION.md).
Run from this directory: python make_fixtures.py. Deterministic; rewrites circuits/pf_*.schx.
Each derived file differs from its source only by the elements removed or added below."""
import re, pathlib
C = pathlib.Path('circuits')
T = 'Circuit, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null'
def elements(text):
    return re.findall(r'  <Element [^\n]*/>\n|  <Element [^\n]*[^/]>\n.*?\n  </Element>\n', text, re.S)
def without(text, component_type=None, name=None):
    out = text
    for e in elements(text):
        if component_type and f'_Type="Circuit.{component_type}, ' in e and (name is None or f'Name="{name}"' in e):
            out = out.replace(e, '', 1)
    if out == text:
        raise SystemExit(f'nothing removed for {component_type} {name}')
    return out
def symbol(pos, rot, ctype, attrs):
    return (f'  <Element Type="Circuit.Symbol, {T}" Rotation="{rot}" Flip="false" Position="{pos}">\n'
            f'    <Component _Type="Circuit.{ctype}, {T}" {attrs} />\n  </Element>\n')
def wire(a, b):
    return f'  <Element Type="Circuit.Wire, {T}" A="{a}" B="{b}" />\n'
def add(text, *parts):
    return text.replace('</Schematic>', ''.join(parts) + '</Schematic>')
rc2 = (C / 'rc2.schx').read_text(encoding='utf-8-sig')
ce = (C / 'ce_amp.schx').read_text(encoding='utf-8-sig')
out = {
    'pf_no_ground.schx': without(rc2, 'Ground'),
    'pf_no_input.schx': without(rc2, 'Input'),
    'pf_no_output.schx': without(rc2, 'Speaker'),
    # C9 from the output node to a node whose only other connection is R9, whose far end is unconnected.
    'pf_no_dc_path.schx': add(rc2, wire('0,-100', '100,-100'), wire('100,-100', '100,-70'),
                              symbol('100,-50', 0, 'Capacitor', 'Capacitance="100 nF" Name="C9"'),
                              wire('100,-30', '100,-20'),
                              symbol('100,0', 0, 'Resistor', 'Resistance="10 kΩ" Name="R9"')),
    # A 9 V rail whose terminal sits on (0,0), the shared end of two ground wires.
    'pf_shorted_rail.schx': add(rc2, symbol('0,0', 0, 'Rail', 'Voltage="9 V" Name="V9"')),
    # R1's resistance replaced by a bare symbol, which LiveSPICE's Quantity.Parse reads as an expression.
    'pf_bad_value.schx': re.sub(r'Resistance="[^"]*" Name="R1"', 'Resistance="foo" Name="R1"', rc2, count=1),
    # D1's saturation current replaced by a bare symbol: a non-resistor property that only fails when solving.
    'pf_bad_diode.schx': re.sub(r'IS="[^"]*"( n="[^"]*" Type="Diode" Name="D1")', r'IS="foo"\1', (C / 'clipper.schx').read_text(encoding='utf-8-sig'), count=1),
    # The TS-9 with its Level pot given a logarithmic taper, for mid-travel taper parity (T-032) without the
    # Newton capping of the Fuzz Face (pre-mortem PM2-09).
    'ts9_log.schx': re.sub(r'Sweep="Linear"([^>]*Name="Level")', r'Sweep="Logarithmic"\1', (C / 'ts9.schx').read_text(encoding='utf-8-sig'), count=1),
    # The collector-base feedback resistor Rf removed: the base has no DC bias, so Q1 is cut off.
    'pf_bjt_cutoff.schx': without(ce, 'Resistor', 'Rf'),
}
assert out['pf_bad_value.schx'] != rc2, 'R1 not found in rc2'
assert 'IS="foo"' in out['pf_bad_diode.schx'], 'D1 not found in clipper'
assert 'Sweep="Logarithmic"' in out['ts9_log.schx'], 'Level not found in ts9'
for name, text in out.items():
    (C / name).write_text(text, encoding='utf-8')
    print('wrote', name)
