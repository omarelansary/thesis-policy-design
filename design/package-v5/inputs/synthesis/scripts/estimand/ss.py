import sys, json, math, random, statistics as st; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/estimand'); sys.dont_write_bytecode=True
from cells import *
cells = a0_cells() + csv_cells()
def q(v,p):
    v=sorted(v);k=(len(v)-1)*p;lo=int(k);hi=min(lo+1,len(v)-1);return v[lo]+(v[hi]-v[lo])*(k-lo)
# 1. sample-size dependence: per-task SD (n^0.5 * SE of ln stat), iid task bootstrap 500 seed 1
rows=[]
for c in cells[5:]:   # csv cells only (23)
    ts=c['tasks']; n=len(ts); rng=random.Random(1); acc={k:[] for k in ('A','MR','MdR','GM','RM')}
    for _ in range(500):
        s=[rng.choice(ts) for _ in ts]; S=stats(c_resample(c,s),list(range(n)))
        for k in acc: acc[k].append(math.log(S[k]))
    sd={k:st.stdev(v)*math.sqrt(n) for k,v in acc.items()}
    # analytic delta method SD of ln A and GM, MR
    num=[c['num'][t] for t in ts]; den=[c['den'][t] for t in ts]; mn=sum(num)/n; md=sum(den)/n
    u=[a/mn-b/md for a,b in zip(num,den)]; sdA=st.stdev(u)
    lr=[math.log(a/b) for a,b in zip(num,den)]; sdG=st.stdev(lr)
    r=[a/b for a,b in zip(num,den)]; sdMR=st.stdev(r)/st.mean(r)
    rows.append(dict(label=c['label'],n=n,dev=not c['label'].startswith('d5'),boot=sd,analytic=dict(A=sdA,GM=sdG,MR=sdMR)))
json.dump(rows,open(SCR+'ss.json','w'),indent=1)
def summ(sel,name):
    print(name,len(sel))
    for k in ('A','MR','MdR','GM','RM'):
        v=[r['boot'][k] for r in sel]; t=[(1.96*x/0.05)**2 for x in v]
        rel=[(r['boot'][k]/r['boot']['GM'])**2 for r in sel]
        print(f"  {k}: per-task SD of ln stat median {q(v,.5):.2f} [p25 {q(v,.25):.2f}, p75 {q(v,.75):.2f}]; tasks for half-width 0.05 median {q(t,.5):.0f}; per-cell n-ratio vs GM median {q(rel,.5):.2f} (p25 {q(rel,.25):.2f}, p75 {q(rel,.75):.2f})")
    for k in ('A','MR','GM'):
        v=[r['analytic'][k] for r in sel]; rel=[(r['analytic'][k]/r['analytic']['GM'])**2 for r in sel]
        print(f"  analytic {k}: SD median {q(v,.5):.2f}; n-ratio vs GM median {q(rel,.5):.2f}")
summ([r for r in rows if r['dev']],'dev cells (task bootstrap, my price tables, pass-mean convention)')
summ([r for r in rows if not r['dev']],'D5 cells')
summ(rows,'all 23')
