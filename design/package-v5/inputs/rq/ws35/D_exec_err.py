"""Letter D: classify every step of Executor / version 6 / code-only practice runs by what happened (step class + result), count per task."""
import json, re, collections
cost = json.load(open('/tmp/claude-1000/s/381466899023/scratchpad/D_cost.json'))
R = {(o['agent'], o['model'], o['task']): o for o in json.load(open('/tmp/claude-1000/s/381466899023/scratchpad/D_results.json'))}
def kind(agent, head, cls):
    h = head
    if agent == 'Executor':
        if re.search(r'is not an offered tool', h): return 'wrong_tool_name'
        if re.search(r'Validation error', h): return 'validation_error'
        if re.match(r'\s*Error:', h) or 'executor-quickjs-runtime' in h or h.startswith('error:'): return 'code_error'
    elif agent == 'version 6':
        if 'needs the program as text' in h: return 'program_arg_error'
        if 'Execution failed' in h: return 'code_error'
        if 'Validation error' in h: return 'validation_error'
        if h.startswith('error:') or h.startswith('Error'): return 'tool_error'
    else:
        if 'Execution failed' in h: return 'code_error'
        if 'Validation error' in h: return 'validation_error'
    return 'ok'
out = collections.defaultdict(lambda: collections.defaultdict(float)); n = collections.Counter()
rows = []
for r in cost:
    if r['agent'] not in ('Executor', 'version 6', 'code-only'): continue
    key = (r['agent'], r['model'], r['task'])
    rs = R[key]['results']
    for grp, ok in (('27', not r['task'].startswith('76f2c72')), ('76f2c72', r['task'].startswith('76f2c72'))):
        if not ok: continue
        k = (r['agent'], r['model'], grp); n[k] += 1
        a = out[k]
        for i, c in enumerate(r['cls']):
            head = rs[i]['head'] if i < len(rs) else ''
            kd = kind(r['agent'], head, c)
            a['steps'] += 1
            a[c] += 1
            a['res_' + kd] += 1
            if kd != 'ok': a['cost_after_fail'] += r['percost'][i]
for k in sorted(out):
    print(k, n[k], {x: round(v / n[k], 2) for x, v in sorted(out[k].items())})
