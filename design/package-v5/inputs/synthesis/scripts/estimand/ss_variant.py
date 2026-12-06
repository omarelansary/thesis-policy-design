import sys, math, random, statistics as st; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/estimand'); sys.dont_write_bytecode=True
from lib import *
D=load_csv()
def q(v,p):
    v=sorted(v);k=(len(v)-1)*p;lo=int(k);hi=min(lo+1,len(v)-1);return v[lo]+(v[hi]-v[lo])*(k-lo)
out={}
for passmode in ('pass1','passmean'):
  for price in ('model','proxy'):
    ratios=[];
    for (s,m,a,p) in sorted(D):
        if a=='a1' or p!=1: continue
        ys=[D[(s,m,'a1',1)]] if passmode=='pass1' else [D[(s,m,'a1',pp)] for pp in (1,2) if (s,m,'a1',pp) in D]
        xs=[D[(s,m,a,1)]] if passmode=='pass1' else [D[(s,m,a,pp)] for pp in (1,2) if (s,m,a,pp) in D]
        if not ys[0]: continue
        ts=sorted(set.intersection(*[set(d) for d in xs+ys]))
        if len(ts)<20 or s=='d5': continue
        num=[sum(d[t]['bill'] for d in xs)/len(xs) for t in ts]; den=[sum(d[t]['bill'] for d in ys)/len(ys) for t in ts]
        if price=='proxy': # reconstruct proxy from csv: need tokens -> skip by recomputing from raw
            pass
        n=len(ts); rng=random.Random(1); bl=[];bg=[]
        for _ in range(500):
            ix=[rng.randrange(n) for _ in ts]
            bl.append(math.log(sum(num[i] for i in ix)/sum(den[i] for i in ix)))
        sdA=st.stdev(bl)*math.sqrt(n); sdm=st.stdev([math.log(a_/b_) for a_,b_ in zip(num,den)])
        ratios.append((sdA/sdm)**2)
    out[(passmode,price)]=(len(ratios),q(ratios,.5),q(ratios,.25),q(ratios,.75))
    if price=='model': print(passmode,'my prices, dev cells (excl d5):',out[(passmode,price)])
