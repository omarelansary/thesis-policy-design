import json,collections
d=json.load(open('/tmp/claude-1000/s/381466899023/scratchpad/D_steps.json'))
by={(r['agent'],r['model'],r['task']):r for r in d}
tasks=sorted({r['task'] for r in d})
print(len(tasks))
for m in ('ds','gl','gp'):
    print('=====',m)
    print('task        v6 bill/req/sol | Exec bill/req/sol | CA bill/req/sol')
    tot=collections.Counter()
    for t in tasks:
        v=by[('version 6',m,t)];e=by[('Executor',m,t)];c=by[('code-only',m,t)]
        print(f"{t:12s} {v['bill']:6.1f} {v['requests']:3d} {v['solved']} | {e['bill']:6.1f} {e['requests']:3d} {e['solved']} | {c['bill']:6.1f} {c['requests']:3d} {c['solved']}")
