"""Letter D: print the step sequence of one practice run (agent, model, task [, width])."""
import json, sys, re
res = json.load(open('/tmp/claude-1000/s/381466899023/scratchpad/D_cost.json'))
ag, m, t = sys.argv[1:4]
w = int(sys.argv[4]) if len(sys.argv) > 4 else 260
for r in res:
    if r['agent'] == ag and r['model'] == m and r['task'] == t:
        print(r['folder'], 'bill', r['bill'], 'solved', r['solved'], 'failed', r['failed checks'], 'ended', r['ended'])
        for i, (s, c, p) in enumerate(zip(r['steps'], r['cls'], r['percost'])):
            for it in s['items']:
                code = (it.get('code') or '').replace('\n', ' ')
                code = re.sub(r"access_token:\s*'[^']+'", "access_token:<tok>", code)
                code = re.sub(r'"password": "[^"]*"', '"password":<pw>', code)
                code = re.sub(r"'password': '[^']*'", "'password':<pw>", code)
                print(f"{i+1:2d} [{c}] cost={p:.1f} think={s['think']} comp={s['comp']} {it['name']} {it.get('inner') or ''} {it.get('q') or ''} :: {code[:w]}")
            if not s['items']:
                print(f"{i+1:2d} [{c}] cost={p:.1f} think={s['think']} comp={s['comp']} NO TOOLCALL finish={s['finish']}")
