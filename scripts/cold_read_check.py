"""Mechanical cold-read checks (protocol 3.6 step 2, plus module checks). Exit 0 when no item is found."""
import glob, json, re, sys, pathlib
items = []
R = lambda p: pathlib.Path(p).read_text(encoding='utf-8')
plan, dec, gates, prof, trace, hand = R('plan/PLAN.md'), R('plan/DECISIONS.md'), R('plan/GATES.md'), R('plan/PROFILE.md'), R('plan/TRACEABILITY.md'), R('HANDOFF.md')
steps = re.findall(r'^### (S-[A-Z0-9]+)', plan, re.M)
if steps[0] != 'S-000': items.append('PLAN does not begin with S-000')
if steps[-2:] != ['S-RETRO', 'S-KNOW']: items.append(f'PLAN does not end with S-RETRO, S-KNOW: {steps[-2:]}')
if 'S-INTEGRATE' not in steps or steps.index('S-INTEGRATE') > steps.index('S-RETRO'): items.append('S-INTEGRATE missing or after S-RETRO')
for s in ('S-REVIEW', 'S-ADVERSARIAL', 'S-LISTEN'):
    if s not in steps: items.append(f'{s} missing')
if '## G-003' not in gates: items.append('G-003 not defined')
if '## G-LISTEN' not in gates: items.append('G-LISTEN not defined')
if 'D-013' not in dec or 'S-MUTATE' not in dec: items.append('S-MUTATE opt-out D-### missing')
for m in ('core v4.0', 'software-ci.md', 'audio.md', 'standard'):
    if m not in prof: items.append(f'PROFILE lacks {m}')
# IDs referenced exist
defined = set(re.findall(r'^### (D-\d+)', dec, re.M)) | set(re.findall(r'^\| (A-\d+)', R('plan/ASSUMPTIONS.md'), re.M))
defined |= {c['id'] for c in json.load(open('research/claims.json'))}
defined |= set(re.findall(r'^## (G-[A-Z0-9]+)', gates, re.M))
tests_text = '\n'.join(R(f) for f in glob.glob('tests/test_*.py'))
tdef = set(re.findall(r'T-(\d{3})', tests_text))
lessons = {p.split('/')[-1][:-3] for p in glob.glob('lessons/L-*.md')} | set(re.findall(r'(L-\d{8}T\d{6}Z-[\w-]+)', R('research/PRIOR_KNOWLEDGE.md')))
knowledge = {p.split('/')[-1][:-3] for p in glob.glob('knowledge/K-*.md')}
for f in ('plan/PLAN.md', 'plan/DECISIONS.md', 'plan/GATES.md', 'plan/TRACEABILITY.md', 'HANDOFF.md'):
    t = R(f)
    for ref in set(re.findall(r'\b([DACG]-[A-Z0-9]+)\b', t)):
        if re.fullmatch(r'[DAC]-\d{3}', ref) and ref not in defined: items.append(f'{f}: {ref} not defined')
        if ref.startswith('G-') and ref not in defined and ref not in ('G-001', 'G-INT'): items.append(f'{f}: {ref} not defined')
    for ref in set(re.findall(r'\bT-(\d{3})\b', t)):
        if ref not in tdef: items.append(f'{f}: T-{ref} has no test')
    for ref in set(re.findall(r'\bS-[A-Z0-9]+\b', t)):
        if ref not in steps and ref not in ('S-MUTATE',): items.append(f'{f}: {ref} not a step')
    for ref in set(re.findall(r'(L-\d{8}T\d{6}Z)(?:-[\w-]+)?', t)):
        if not any(l.startswith(ref) for l in lessons): items.append(f'{f}: lesson {ref} unknown')
# every test maps to a step in TRACEABILITY
for t in sorted(tdef):
    if f'T-{t}' not in trace and not re.search(rf'T-0*{int(t)//1:03d}', trace):
        # ranges like T-013 to T-017
        rng = [(int(a), int(b)) for a, b in re.findall(r'T-(\d{3}) to T-(\d{3})', trace)]
        if not any(a <= int(t) <= b for a, b in rng): items.append(f'T-{t} not in TRACEABILITY')
# failure-swallowing idioms in plan commands
for f in ('plan/PLAN.md', 'plan/ENVIRONMENT.md'):
    for bad in ('|| true', 'continue-on-error: true', 'set +e'):
        if bad in R(f): items.append(f'{f}: contains {bad}')
# superseded phrases (lesson L-20261107T201002Z)
for f in glob.glob('plan/*.md') + ['HANDOFF.md']:
    for phrase in ('pd netlist', 'temp=21.02 ', '21.0245', 'iPlug2 (MIT)', 'Starting test:'):
        if phrase in R(f): items.append(f'{f}: superseded phrase {phrase!r}')
# HANDOFF restates required rules
for r in ('### Rule 6', '### Rule 9', '### Rule 11', '### Rule 12', '### Rule 13', '### Rule 14', '### Rule 15', '### Rule 16', '## Gate record'):
    if r not in hand: items.append(f'HANDOFF lacks {r}')
for f in ('plan/TEMPLATES.md', 'scripts/check_knowledge_schema.py'):
    if not pathlib.Path(f).is_file(): items.append(f'{f} missing')
# no review reports on the generation branch
for f in ('reviews/CODE_REVIEW.md', 'reviews/ADVERSARIAL_REVIEW.md', 'reviews/MUTATION.md'):
    if pathlib.Path(f).exists(): items.append(f'{f} must not exist on the generation branch')
# platform mapping
for p in ('windows-2022', 'ubuntu-24.04', 'D-012'):
    if p not in trace: items.append(f'TRACEABILITY platform mapping lacks {p}')
# step template fields
fields = ['Tier', 'Profile', 'Depends on', 'Inputs', 'Actions', 'Outputs', 'Evidence produced', 'Done when', 'Checkpoint', 'On failure', 'Gate', 'Relevant decisions/claims', 'Lessons applied', 'Exclusive resources']
for blk in re.split(r'^### ', plan, flags=re.M)[1:]:
    sid = blk.split()[0]
    for fld in fields:
        if f'- {fld}:' not in blk: items.append(f'{sid}: field {fld} missing')
print('\n'.join(items) or 'zero items')
sys.exit(1 if items else 0)
