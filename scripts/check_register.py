"""R7 step 4: every external URL in research/rounds/*.md and research/claims.json is covered by a row of the source
register (same URL, or a URL under a registered repository or host prefix); every register row has 12 cells.
Exit 0 when complete."""
import glob, json, re, sys
reg = glob.glob('knowledge/K-*-source-register-*.md')
assert len(reg) == 1, reg
rows = [l for l in open(reg[0], encoding='utf-8').read().splitlines() if re.match(r'\| \d+ \|', l)]
problems = [f'row {r[:20]} has {r.count("|") - 1} cells' for r in rows if r.count('|') - 1 != 12]
reg_urls = [r.split('|')[3].strip() for r in rows]
def host(u): return re.sub(r'^(https?://[^/]+).*', r'\1', u)
def covered(u):
    u = u.rstrip(').,')
    return any(u == x or u.startswith(x.rstrip('/') + '/') or u.startswith(x + '/') for x in reg_urls) or \
        any(host(u) == host(x) and 'github.com' not in u for x in reg_urls)
urls = set()
for f in glob.glob('research/rounds/*.md'):
    urls |= set(re.findall(r'https?://[^\s|)`]+', open(f, encoding='utf-8').read()))
for c in json.load(open('research/claims.json')):
    urls |= {s['url'] for s in c['sources'] if s['url'].startswith('http')}
missing = sorted(u for u in urls if not covered(u))
problems += [f'not in register: {u}' for u in missing]
print('\n'.join(problems) or f'register complete: {len(rows)} rows cover {len(urls)} URLs')
sys.exit(1 if problems else 0)
