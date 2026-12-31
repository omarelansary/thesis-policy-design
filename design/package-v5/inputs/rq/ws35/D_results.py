"""Letter D: for every practice run of Executor (ws28), version 6 (ws31), code-only (ws24): the result text the agent saw after each step
(taken from the last request's message list) and a rough error flag. Output: scratchpad D_results.json"""
import json, glob, re, collections
ROOT = '/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
steps = json.load(open('/tmp/claude-1000/s/381466899023/scratchpad/D_steps.json'))
ERR = re.compile(r'Validation error|Traceback|Exception|"ok": false|Error|error:|not found|Execution failed|No tool|unknown|Unknown|Unauthorized|401|422|404', re.I)
out = []
for r in steps:
    p = glob.glob(ROOT + r['folder'] + '/experiments/outputs/*/tasks/%s/logs/lm_calls.jsonl' % r['task'])[0]
    last = None
    for l in open(p):
        last = json.loads(l)
    msgs = last['input']['messages']
    N = len(r['steps'])
    res = []
    if r['agent'] == 'code-only':
        idx = max(i for i, m in enumerate(msgs) if m['role'] == 'user' and 'now generate code to solve the actual task' in (m['content'] if isinstance(m['content'], str) else ''))
        after = [m for m in msgs[idx + 1:] if m['role'] == 'user']
        res = [[(m['content'] if isinstance(m['content'], str) else json.dumps(m['content']))] for m in after]
    else:
        tool = [m for m in msgs if m['role'] == 'tool']
        # number of tool messages for this task's steps 1..N-1 (final step has no result in the list)
        counts = [len(s['items']) for s in r['steps']]
        need = sum(counts[:-1])
        tl = tool[len(tool) - need:] if need else []
        k = 0
        for c in counts[:-1]:
            res.append([(m['content'] if isinstance(m['content'], str) else json.dumps(m['content'])) for m in tl[k:k + c]])
            k += c
    rr = []
    for lst in res:
        txt = ' '.join(lst)
        txt = re.sub(r'eyJ[\w\-\.]+', '<tok>', txt)
        rr.append({'len': sum(len(x) for x in lst), 'head': txt[:300], 'err': bool(ERR.search(txt[:3000]))})
    out.append({'agent': r['agent'], 'model': r['model'], 'task': r['task'], 'results': rr, 'nsteps': N})
json.dump(out, open('/tmp/claude-1000/s/381466899023/scratchpad/D_results.json', 'w'))
c = collections.Counter()
for o in out:
    c[(o['agent'], o['model'], len(o['results']) == o['nsteps'] - 1 or len(o['results']) == o['nsteps'])] += 1
print(c)
