"""Letter D: what the requests of Executor / version 6 / code-only are, per task (27 tasks without kind 76f2c72 and the 3 tasks of that kind apart).
Kinds: discover (search tools, describe tools, read API docs), preamble (only profile / passwords / login / date calls), retry (step after a step whose result was an error),
final (complete_task), work (the rest: data calls, programs, actions)."""
import json, re, collections
cost = json.load(open('/tmp/claude-1000/s/381466899023/scratchpad/D_cost.json'))
R = {(o['agent'], o['model'], o['task']): o for o in json.load(open('/tmp/claude-1000/s/381466899023/scratchpad/D_results.json'))}
PRE = re.compile(r'(show_profile|show_account_passwords|login$|get_current_date_and_time)')
def is_err(agent, head):
    if agent == 'Executor':
        return bool(re.search(r'is not an offered tool|Validation error|^\s*Error|MCP error|"ok": false', head))
    return bool(re.search(r'Execution failed|needs the program as text|^error:|arguments must be', head))
def names(agent, s):
    out = []
    for it in s['items']:
        if agent == 'Executor': out += it['apps']
        elif agent == 'version 6': out += [it.get('inner') or ''] if it['name'] == 'tools__call' else []
        else: out += [x.split('.')[-1] for x in it['apps']]
    return out
def kinds(r):
    ks = []
    rs = R[(r['agent'], r['model'], r['task'])]['results']
    for i, (s, c) in enumerate(zip(r['steps'], r['cls'])):
        prev_err = i > 0 and i - 1 < len(rs) and is_err(r['agent'], rs[i - 1]['head'])
        nm = names(r['agent'], s)
        if c == 'final': k = 'final'
        elif c == 'discover': k = 'discover'
        elif nm and all(PRE.search(x) for x in nm) and not prev_err: k = 'preamble'
        elif prev_err: k = 'retry'
        else: k = 'work'
        ks.append(k)
    return ks
out = collections.defaultdict(lambda: collections.defaultdict(float)); n = collections.Counter()
for r in cost:
    if r['agent'] not in ('Executor', 'version 6', 'code-only'): continue
    grp = '76f2c72' if r['task'].startswith('76f2c72') else '27 tasks'
    k = (r['model'], r['agent'], grp); n[k] += 1
    ks = kinds(r)
    for kk, p in zip(ks, r['percost']):
        out[k]['n_' + kk] += 1; out[k]['c_' + kk] += p
    out[k]['req'] += len(ks); out[k]['bill'] += r['bill']
if __name__ == '__main__':
    for k in sorted(n):
        if k[2] != '27 tasks': continue
        a = out[k]
        print(k, 'req %.1f bill %.1f |' % (a['req'] / n[k], a['bill'] / n[k]),
              ' | '.join('%s %.1f steps %.1f cost' % (x, a['n_' + x] / n[k], a['c_' + x] / n[k]) for x in ('discover', 'preamble', 'work', 'retry', 'final')))
