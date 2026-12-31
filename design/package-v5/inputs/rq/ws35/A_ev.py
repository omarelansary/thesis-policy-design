import json,os,collections,statistics as st,sys
R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
d=json.load(open('/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35/runs.json'))
def events(folder):
    out=collections.defaultdict(list)
    p=R+folder+'/events.jsonl'
    for l in open(p):
        r=json.loads(l); out[r['task']].append(r)
    return out
def summ(model,agent,S):
    rows=[r for r in d if r['set']==S and r['model']==model and r['agent']==agent]
    folders=sorted(set(r['folder'] for r in rows))
    res={}
    for f in folders:
        ev=events(f)
        for t,es in ev.items():
            if agent=='ODFuse':
                steps=[e for e in es if e['type']=='code']
                ncalls=sum(len(e['names']) for e in steps)
                zero=sum(1 for e in steps if not e['names'])
                res[t]=dict(steps=len(steps),calls=ncalls,zerosteps=zero)
            else:
                cs=[e for e in es if e['type']=='call']
                stp=set(e['step'] for e in cs)
                prog=[e for e in es if e['type']=='program']
                inner=sum(len(e['calls']) for e in prog)
                res[t]=dict(steps=len(stp),calls=len([e for e in cs if e.get('inner','?')!='tools__program']),progsteps=len([e for e in cs if e.get('inner','?')=='tools__program']),innercalls=inner,needed_false=len([e for e in cs if e.get('needed') is False and e.get('inner','?')!='tools__program']),needed_true=len([e for e in cs if e.get('needed') is True]))
    return res
if __name__=='__main__':
    m=sys.argv[1];S=sys.argv[2]
    for a in ['ODFuse','version 6']:
        r=summ(m,a,S)
        ks=list(next(iter(r.values())).keys())
        print(a,len(r),{k:round(st.mean(v[k] for v in r.values()),2) for k in ks})
