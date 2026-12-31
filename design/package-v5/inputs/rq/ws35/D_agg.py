import json,collections,statistics as S
d=json.load(open('/tmp/claude-1000/s/381466899023/scratchpad/D_steps.json'))
print('steps==requests mismatches',sum(1 for r in d if len(r['steps'])!=r['requests']))
def key(r):return (r['agent'],r['model'])
agg=collections.defaultdict(lambda:collections.defaultdict(float)); n=collections.Counter()
for r in d:
    k=key(r); n[k]+=1
    a=agg[k]; a['req']+=len(r['steps'])
    for s in r['steps']:
        its=s['items']
        a['calls_in_req']+=len(its)
        if len(its)>1:a['multi_req']+=1
        cl=set(c for i in its for c in i['cls'])
        for c in cl: a['step_'+c]+=1
        # discovery-only step (no app)
        if r['agent']=='Executor':
            if ('search' in cl or 'describe' in cl or 'skills' in cl) and 'app' not in cl: a['discovery_only']+=1
            if 'compute' in cl and len(cl)==1: a['compute_only']+=1
            for i in its: a['app_calls']+=len(i['apps'])
            if 'app' in cl and len([1 for i in its for _ in i['apps']])==1: a['single_app_step']+=1
        elif r['agent']=='version 6':
            for i in its:
                if i['name']=='tools__call':a['app_calls']+=1
        else:
            for i in its: a['app_calls']+=len(i['apps'])
            if 'docs' in cl and 'app' not in cl: a['discovery_only']+=1
for k in sorted(agg):
    print(k,n[k],{x:round(v/n[k],2) for x,v in sorted(agg[k].items())})
