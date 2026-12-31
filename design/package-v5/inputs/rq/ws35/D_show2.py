"""Letter D: step + result interleaved for one practice run. Usage: agent model task [codewidth] [reswidth] [first_step]"""
import json, sys, re
res = json.load(open('/tmp/claude-1000/s/381466899023/scratchpad/D_cost.json'))
R = {(o['agent'], o['model'], o['task']): o for o in json.load(open('/tmp/claude-1000/s/381466899023/scratchpad/D_results.json'))}
ag, m, t = sys.argv[1:4]
w = int(sys.argv[4]) if len(sys.argv) > 4 else 200
rw = int(sys.argv[5]) if len(sys.argv) > 5 else 150
f0 = int(sys.argv[6]) if len(sys.argv) > 6 else 1
def clean(s):
    s = re.sub(r"access_token\s*[:=]\s*['\"][^'\"]+['\"]", "access_token=<tok>", s)
    s = re.sub(r"eyJ[\w\-\.]+", "<tok>", s)
    s = re.sub(r'"password": "[^"]*"', '"password":<pw>', s)
    return re.sub(r'\s+', ' ', s)
for r in res:
    if r['agent'] == ag and r['model'] == m and r['task'] == t:
        print('##', ag, m, t, 'bill', r['bill'], 'solved', r['solved'], 'requests', r['requests'], 'ended', r['ended'], 'failed', [x[:60].replace('\n', ' ') for x in r['failed checks']])
        rs = R[(ag, m, t)]['results']
        for i, (s, c, p) in enumerate(zip(r['steps'], r['cls'], r['percost'])):
            if i + 1 < f0: continue
            for it in s['items']:
                code = clean(it.get('code') or it.get('inner') or '')
                if it.get('q'): code = 'Q=' + it['q'] + ' ' + code
                print(f"{i+1:2d}[{c[:4]} {p:.1f} th{s['think']}] {it['name'][-12:]} {code[:w]}")
            if not s['items']: print(f"{i+1:2d}[{c[:4]} {p:.1f} th{s['think']}] NO TOOLCALL finish={s['finish']}")
            if i < len(rs): print('      ->', clean(rs[i]['head'])[:rw])
