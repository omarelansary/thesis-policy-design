import sys, math, statistics as st; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/estimand'); sys.dont_write_bytecode=True
from cells import *
def tq(df,p=0.975):
    z=1.959964
    return z+(z**3+z)/(4*df)+(5*z**5+16*z**3+3*z)/(96*df**2)
def cl_sums(c):
    cl=clusters(c,c['tasks']); X=[sum(c['num'][t] for t in v) for v in cl.values()]; Y=[sum(c['den'][t] for t in v) for v in cl.values()]
    return X,Y
def fieller(X,Y):
    m=len(X); xb=sum(X)/m; yb=sum(Y)/m
    Sxx=sum((x-xb)**2 for x in X); Syy=sum((y-yb)**2 for y in Y); Sxy=sum((x-xb)*(y-yb) for x,y in zip(X,Y))
    g=tq(m-1)**2*m/(m-1)
    a=m*m*yb*yb-g*Syy; b=-2*(m*m*xb*yb-g*Sxy); c0=m*m*xb*xb-g*Sxx
    if a<=0: return None
    disc=b*b-4*a*c0
    if disc<0: return None
    return ((-b-math.sqrt(disc))/(2*a),(-b+math.sqrt(disc))/(2*a))
def delta(X,Y):
    m=len(X); rho=sum(X)/sum(Y); e=[x-rho*y for x,y in zip(X,Y)]; eb=sum(e)/m
    se=math.sqrt(m/(m-1)*sum((v-eb)**2 for v in e))/sum(X)    # SE of ln A
    t=tq(m-1); return (rho*math.exp(-t*se), rho*math.exp(t*se), se)
def logt_gm(c):
    # GM: t interval on mean ln r, clustered by scenario (cluster means of task log ratios weighted by size via cluster sums)
    cl=clusters(c,c['tasks']); L=[sum(math.log(c['num'][t]/c['den'][t]) for t in v) for v in cl.values()]; N=[len(v) for v in cl.values()]
    m=len(L); mu=sum(L)/sum(N); e=[l-mu*n for l,n in zip(L,N)]; se=math.sqrt(m/(m-1)*sum(v*v for v in e))/sum(N); t=tq(m-1)
    return (math.exp(mu-t*se),math.exp(mu+t*se))
res={}
for c in a0_cells()[:2]+[x for x in csv_cells() if x['label'] in ('d4/glm_scads/ps-vs-a1','deepseek/ds_scads/ps-vs-a1','main_groupb/glm/ca-vs-a1','d5/ds_scads/ps-vs-a1')]:
    X,Y=cl_sums(c); A=sum(X)/sum(Y); f=fieller(X,Y); d=delta(X,Y); ci,_,_=boot(c,2000,0)
    g=logt_gm(c); GM=stats(c,c['tasks'])['GM']
    fm=lambda v:'n/a' if v is None else f'{v[0]:.2f} to {v[1]:.2f}'
    print(f"{c['label']}: A {A:.3f} | percentile boot {ci['A'][0]:.2f} to {ci['A'][1]:.2f} | delta-log(t) {d[0]:.2f} to {d[1]:.2f} | Fieller {fm(f)} | GM {GM:.3f}: boot {ci['GM'][0]:.2f} to {ci['GM'][1]:.2f}, t-log {g[0]:.2f} to {g[1]:.2f}")
