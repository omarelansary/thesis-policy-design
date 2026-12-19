"""HTTP 401 errors: is the access token passed in a failing call one the environment actually issued earlier in the same task? python3 -I s7_tokens.py -> s7_tokens.json"""
import sys, os, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from extract_features import parse_env
TOK = re.compile(r"'access_token': '([^']+)'")
OUTTOK = re.compile(r'"access_token": "([^"]+)"')
R = {}
for m, a in [('deepseek', 'a1'), ('deepseek', 'pol'), ('deepseek', 'pol_nocon'), ('gptoss', 'a1'), ('gptoss', 'pol'), ('glm', 'a1'), ('glm', 'pol')]:
    tot = collections.Counter(); tasks_with = 0; tasks_n = 0
    per = []
    for r in D[(m, a)].values():
        bn = os.path.basename(r['folder'])
        env = parse_env(os.path.join(PKG, r['folder'], 'experiments', 'outputs', bn, 'tasks', r['task'], 'logs', 'environment_io.md'))
        if not env: continue
        tasks_n += 1
        issued = set(); c = collections.Counter()
        for _, code_, out in env:
            for t in OUTTOK.findall(out): issued.add(t)
            if 'Execution failed' in out[:60] and 'status code is 401' in out:
                ts = TOK.findall(code_)
                if not ts: c['401_no_token_arg'] += 1; continue
                t = ts[0]
                c['401_token_issued_earlier' if t in issued else '401_token_NOT_issued(misc/mis-copied)'] += 1
        if c: tasks_with += 1
        tot.update(c)
        per.append((r['success'], sum(c.values())))
    R[f'{m}/{a}'] = {'tasks': tasks_n, 'tasks_with_401': tasks_with, **dict(tot),
                     'success_with_401>=3': [sum(1 for s, n in per if n >= 3), sum(1 for s, n in per if n >= 3 and s)], 'success_with_401<3': [sum(1 for s, n in per if n < 3), sum(1 for s, n in per if n < 3 and s)]}
json.dump(R, open(os.path.join(HERE, 's7_tokens.json'), 'w'), indent=1)
for k, v in R.items(): print(k, json.dumps(v, separators=(',', ':')))
