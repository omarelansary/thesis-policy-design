import json,collections,statistics as st,sys
R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
d=json.load(open('/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35/runs.json'))
def calls(folder):
    out=collections.defaultdict(list)
    for l in open(R+folder+'/trace/calls.jsonl'):
        r=json.loads(l); out[r['task']].append(r)
    return out
def load(model,agent,S):
    res={}
    for f in sorted(set(r['folder'] for r in d if r['set']==S and r['model']==model and r['agent']==agent)):
        for t,cs in calls(f).items(): res[t]=cs
    return res
if __name__=='__main__':
    model=sys.argv[1]
    for agent,S in [('ODFuse','runs-ws33'),('version 6','runs-ws33'),('code-only','runs-ws24'),('ODFuse','runs-ws31')]:
        res=load(model,agent,S)
        ths=[sum(c.get('reasoning_tokens') or 0 for c in cs) for cs in res.values()]
        n=len(ths)
        print(agent,S,'tasks',n,'mean think',round(st.mean(ths)),'median',st.median(ths),'p10',sorted(ths)[n//10],'p90',sorted(ths)[9*n//10],'max',max(ths),'min',min(ths))
        # by step index
        bystep=collections.defaultdict(list)
        for cs in res.values():
            for i,c in enumerate(cs,1): bystep[min(i,10)].append(c.get('reasoning_tokens') or 0)
        print('  by step:',{k:(round(st.mean(v)),len(v)) for k,v in sorted(bystep.items())})
        # total share of top steps
        allc=[c.get('reasoning_tokens') or 0 for cs in res.values() for c in cs]
        print('  calls',len(allc),'mean per call',round(st.mean(allc)),'median',st.median(allc),'share of thinking in calls >3000:',round(sum(x for x in allc if x>3000)/sum(allc),2),'n>3000',sum(1 for x in allc if x>3000))
