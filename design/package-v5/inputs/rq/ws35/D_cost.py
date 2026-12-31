"""Letter D: attribute each practice run's bill to its steps (same billing as ws35_table: new 1, repeated 0.08, output 4, thousand units),
using trace/calls.jsonl prompt and completion tokens, and classes from D_steps.json."""
import json,collections,sys
ROOT='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
d=json.load(open('/tmp/claude-1000/s/381466899023/scratchpad/D_steps.json'))
cache={}
def trace(folder):
    if folder not in cache:
        rows=collections.defaultdict(list)
        for l in open(ROOT+folder+'/trace/calls.jsonl'):
            x=json.loads(l); rows[x['task']].append(x)
        cache.clear(); cache[folder]=rows
    return cache[folder]
def stepclass(agent,s):
    cl=set(c for i in s['items'] for c in i['cls'])
    if agent=='Executor':
        if 'complete' in cl: return 'final'
        if 'app' in cl: return 'app'
        if cl & {'search','describe','skills'}: return 'discover'
        return 'other'
    if agent=='version 6':
        if 'complete' in cl: return 'final'
        if 'program' in cl: return 'program'
        if 'call' in cl: return 'app'
        if 'search' in cl: return 'discover'
        return 'other'
    if 'complete' in cl: return 'final'
    if 'app' in cl: return 'app'
    if 'docs' in cl: return 'discover'
    return 'other'
res=[]
bad=0
for r in d:
    tr=trace(r['folder'])[r['task']]
    if len(tr)==len(r['steps'])+1: tr=tr[1:]
    N=len(tr)
    if N!=len(r['steps']): bad+=1; continue
    P=[t['prompt'] for t in tr]; C=[t['completion'] for t in tr]
    tot=0; per=[]
    for i in range(N):
        c=4*C[i]
        if i==0: c+=P[0]
        else: c+=0.08*P[0]
        if i<N-1:
            n=P[i+1]-P[i]
            c+=n*(1+0.08*(N-i-2))
        per.append(c/1000)
    pred=r['parts'][0]
    r['cost_check']=(sum(per)+pred, r['bill'])
    r['percost']=per
    r['cls']=[stepclass(r['agent'],s) for s in r['steps']]
    res.append(r)
print('bad',bad,'mean abs rel err',sum(abs(r['cost_check'][0]-r['cost_check'][1])/r['cost_check'][1] for r in res)/len(res))
json.dump(res,open('/tmp/claude-1000/s/381466899023/scratchpad/D_cost.json','w'))
agg=collections.defaultdict(lambda:collections.defaultdict(float)); n=collections.Counter()
for r in res:
    k=(r['agent'],r['model']); n[k]+=1
    for c,p in zip(r['cls'],r['percost']):
        agg[k][c]+=p; agg[k]['n_'+c]+=1
    agg[k]['pred']+=r['parts'][0]
for k in sorted(agg):
    print(k,' '.join(f"{x}={v/n[k]:.1f}" for x,v in sorted(agg[k].items())))
