"""Letter D: task instruction text per kind (first task of each kind) from a practice code-only run."""
import json,glob,re
ROOT='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
d=json.load(open('/tmp/claude-1000/s/381466899023/scratchpad/D_steps.json'))
seen=set()
for r in d:
    if r['agent']!='code-only' or r['model']!='ds': continue
    p=glob.glob(ROOT+r['folder']+'/experiments/outputs/*/tasks/%s/logs/lm_calls.jsonl'%r['task'])[0]
    x=json.loads(open(p).readline())
    m=x['input']['messages'][-1]['content']
    t=re.search(r'Task: (.*)',m,re.S)
    print(r['task'],'|',(t.group(1) if t else m[-300:]).strip().replace('\n',' ')[:260])
