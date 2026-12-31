import json,collections
res=json.load(open('/tmp/claude-1000/s/381466899023/scratchpad/D_cost.json'))
ROOT='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
def tr(r):
    rows=[json.loads(l) for l in open(ROOT+r['folder']+'/trace/calls.jsonl')]
    rows=[x for x in rows if x['task']==r['task']]
    if len(rows)==len(r['steps'])+1: rows=rows[1:]
    return rows
def summ(filt,label):
    agg=collections.defaultdict(lambda:collections.defaultdict(float));n=collections.Counter()
    for r in res:
        if not filt(r):continue
        k=(r['agent'],r['model']); n[k]+=1
        T=tr(r);P=[t['prompt'] for t in T]
        for i,c in enumerate(r['cls']):
            a=agg[k]
            a['cost_'+c]+=r['percost'][i]; a['cnt_'+c]+=1
            if i<len(P)-1: a['tok_'+c]+=P[i+1]-P[i]; a['tokn_'+c]+=1
        a['bill']+=r['bill']
    print('###',label)
    for k in sorted(n):
        a=agg[k]; N=n[k]
        s=f"{k} bill={a['bill']/N:.1f} "
        for c in ('discover','app','program','final','other'):
            if a['cnt_'+c]: s+=f"| {c}: steps/task={a['cnt_'+c]/N:.2f} cost/task={a['cost_'+c]/N:.1f} ({a['cost_'+c]/a['bill']*100:.0f}%) new tok/step={a['tok_'+c]/max(a['tokn_'+c],1):.0f} "
        print(s)
summ(lambda r:not r['task'].startswith('76f2c72'),'27 tasks without kind 76f2c72')
summ(lambda r:r['task'].startswith('76f2c72'),'kind 76f2c72 only')
