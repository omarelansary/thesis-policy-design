import json,sys,collections
R='/home/omar/Documents/thesis-policy-design/exchange/prior-work/v5-probes/results/'
def load(files):
    rows=[]
    for f in files:
        for l in open(R+f):
            l=l.strip()
            if l: rows.append(json.loads(l))
    return rows
def tot(rows,price,label,cap=None):
    pin,pout,pr=price
    per=collections.defaultdict(lambda:[0,0,0,0,0,0.0,0,0])
    first={}
    for r in rows:
        if r['status']!='ok': continue
        t=r['task']; p=per[t]
        c=r.get('cached') or 0
        p[0]+=r['prompt'];p[1]+=c;p[2]+=r['completion'];p[3]+=1
        if r.get('predictor_call'): p[4]+=1
        p[5]+= (r['prompt']-c)*pin/1e6 + c*pr/1e6 + r['completion']*pout/1e6
        p[6]+=r.get('cost') or 0
        if t not in first and not r.get('predictor_call'): first[t]=r
    # step capped: calls>=~50
    capped=[t for t,p in per.items() if p[3]>=49]
    # prefix read share
    pre=0;bill=sum(p[5] for p in per.values())
    for t,r in first.items():
        c=r.get('cached') or 0
        pre+=c*pr/1e6
    print(label,'tasks',len(per),'calls',sum(p[3] for p in per.values()),'prompt',sum(p[0] for p in per.values()),'cached',sum(p[1] for p in per.values()),'compl',sum(p[2] for p in per.values()),'computed bill %.4f'%bill,'reported cost %.4f'%sum(p[6] for p in per.values()),'capped',len(capped),'capped share of bill %.0f%%'%(100*sum(per[t][5] for t in capped)/bill),'first-call cached-read share %.1f%%'%(100*pre/bill))
    return per,capped,bill
MM=(0.24,0.96,0.048); GL=(0.70,2.20,0.13)
b1r=load(['R3-B/r3-b-b1r-partial-calls.jsonl','R3-B/r3-b-b1r-repeat-calls.jsonl','R3-B/r3-b-b1r2-rest-calls.jsonl'])
print(collections.Counter(r['task'] for r in b1r).most_common(3), len(set(r['task'] for r in b1r)))
