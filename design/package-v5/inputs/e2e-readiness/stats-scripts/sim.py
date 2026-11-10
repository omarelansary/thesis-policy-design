import sys; sys.path.insert(0,"/home/omar/.claude/jobs/54b71024/tmp/r1-stats")
from lib import *
from est import contr,E_ROT,E_DROP
rnd=random.Random(7)
C=contr()
def pop(c):
    runsC,runsT=c; nr=len(runsC)
    tasks=list(runsC[0]); cl={}
    for t in tasks:
        cl.setdefault(scen(t),[]).append(t)
    return runsC,runsT,cl
def draw(c,m,r):
    runsC,runsT,cl=pop(c); keys=list(cl); rows=[]
    for k in range(m):
        s=rnd.choice(keys)
        for t in cl[s]:
            ic=[rnd.randrange(len(runsC)) for _ in range(r)]; it=[rnd.randrange(len(runsT)) for _ in range(r)]
            # r runs drawn with replacement from the observed runs (r<=2 observed; r=2 draws may repeat a run -> slight understatement of noise)
            if r==2 and len(runsC)==2: ic=[0,1]; it=[0,1]
            rows.append(dict(t=t,s=f'{s}#{k}',sc=sum(runsC[i][t][0] for i in ic)/r,st=sum(runsT[i][t][0] for i in it)/r,
              cc=sum(runsC[i][t][1] for i in ic)/r,ct=sum(runsT[i][t][1] for i in it)/r,nc=0,nt=0,
              capped=any(runsC[i][t][2]>=48 for i in ic) or any(runsT[i][t][2]>=48 for i in it)))
    return rows
def truth(c):
    T=[]; runsC,runsT=c
    for t in runsC[0]:
        T.append(dict(sc=sum(r[t][0] for r in runsC)/len(runsC),st=sum(r[t][0] for r in runsT)/len(runsT),cc=sum(r[t][1] for r in runsC)/len(runsC),ct=sum(r[t][1] for r in runsT)/len(runsT)))
    return E_ROT(T), sum(x['st']-x['sc'] for x in T)/len(T)
names=['MiniMax B2(subset)/B1(all), r1 vs r1','MiniMax B2/B1, mean of 2 runs','GLM B2/B1, 1 run']
# MiniMax: use both runs as population (build 2-run view)
mm=D['MiniMax-R3']; c_mm=([mm['B1']['r1'],mm['B1']['r2']],[mm['B2']['r1'],mm['B2']['r2']])
g=D['GLM-R3']; c_g=([g['B1']['r1']],[g['B2']['r1']])
for lab,c in [('MiniMax',c_mm),('GLM',c_g)]:
    tl,ts=truth(c)
    for m,r in [(19,1),(19,2),(49,1),(49,2),(105,1),(105,2)]:
        if r==2 and len(c[0])==1: continue
        hwl=[];hws=[];covl=0;covs=0;N=120
        for _ in range(N):
            T=draw(c,m,r)
            lo,hi=boot_ci(T,E_ROT,B=250,seed=rnd.randrange(10**6)); hwl.append((hi-lo)/2); covl+= lo<=tl<=hi
            f=lambda U:sum(x['st']-x['sc'] for x in U)/len(U)
            lo,hi=boot_ci(T,f,B=250,seed=rnd.randrange(10**6)); hws.append((hi-lo)/2); covs+= lo<=ts<=hi
        print(f'{lab} m={m} r={r}: logROT mean hw={st.mean(hwl):.3f} (=+-{100*(math.exp(st.mean(hwl))-1):.0f}%) cover={covl/N:.2f} | succ hw={100*st.mean(hws):.1f} pts cover={covs/N:.2f}')
