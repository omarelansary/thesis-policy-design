import sys, json, math, statistics as st; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/estimand'); sys.dont_write_bytecode=True
from cells import *
R=json.load(open(SCR+'results.json'))
R=[r for r in R if not r['label'].startswith('A0/ds/H-vs-A1 (first') ] # keep co-headline 1 only as the A0 base; other A0 cells (PS, CA, K0) are distinct contrasts
def q(v,p):
    v=sorted(v);k=(len(v)-1)*p;lo=int(k);hi=min(lo+1,len(v)-1);return v[lo]+(v[hi]-v[lo])*(k-lo)
print('cells',len(R))
# disagreement
near=[r for r in R if 0.75<=r['base']['A']<=1.33]
print('cells with A in 0.75-1.33:',len(near),' point disagree 5stat',sum(r['point_disagree'] for r in near),' 4stat',sum(r['point_disagree4'] for r in near))
print('all cells point disagree 5stat',sum(r['point_disagree'] for r in R),' 4stat',sum(r['point_disagree4'] for r in R),'of',len(R))
print('median bootstrap disagreement share, near cells: 5stat',round(st.median([r['boot_disagree'] for r in near]),2),' 4stat',round(st.median([r['boot_disagree4'] for r in near]),2))
# A vs GM sign alone
print('A vs GM disagree in sign of (stat-1):',sum((r['base']['A']>1)!=(r['base']['GM']>1) for r in R), ' A vs MR:',sum((r['base']['A']>1)!=(r['base']['MR']>1) for r in R),' A vs MdR:',sum((r['base']['A']>1)!=(r['base']['MdR']>1) for r in R))
# CI includes 1 vs not: agreement between A and GM about "interval excludes 1"
ex=lambda r,k: not(r['ci'][k][0]<=1<=r['ci'][k][1])
for k in ('A','MR','MdR','GM','RM'): print('CI excludes 1:',k,sum(ex(r,k) for r in R))
print('A and GM differ on "CI excludes 1":',sum(ex(r,'A')!=ex(r,'GM') for r in R), [r['label'] for r in R if ex(r,'A')!=ex(r,'GM')])
# LOO width on log scale
for lab,key in (('LOO task','loo_task'),('LOO scenario','loo_scen')):
    for k in ('A','MR','MdR','GM'):
        w=[math.log(r[key][k]['max'][0]/r[key][k]['min'][0]) for r in R]
        flips=sum(r[key][k]['min'][0]<1<r[key][k]['max'][0] for r in R)
        print(lab,k,'median log-range width',round(q(w,.5),3),'p75',round(q(w,.75),3),'max',round(max(w),3),'cells whose leave-out range straddles 1:',flips)
# top-k
for k in ('1','3','5'):
    print('top',k,'share of arm bill: median',round(q([r['topk_x'][k] for r in R],.5),3),'max',round(max(r['topk_x'][k] for r in R),3),'| baseline A1: median',round(q([r['topk_y'][k] for r in R],.5),3),'max',round(max(r['topk_y'][k] for r in R),3))
# capped effect
for k in ('A','MR','MdR','GM'):
    d=[abs(math.log(r['excl_capped'][k]/r['base'][k])) for r in R if r['excl_capped']]
    print('excl. capped: |ln change|',k,'median',round(q(d,.5),3),'max',round(max(d),3),'n',len(d))
# identity and lognormal gap
rowsE=[]
for c in a0_cells()[:1]+csv_cells():
    ts=c['tasks']; S=stats(c,ts)
    lx=[math.log(c['num'][t]) for t in ts]; ly=[math.log(c['den'][t]) for t in ts]
    gx=math.exp(sum(lx)/len(lx)); gy=math.exp(sum(ly)/len(ly))
    rowsE.append((c['label'],S['GM'],gx/gy,math.log(S['A']/S['GM']),(st.pvariance(lx)-st.pvariance(ly))/2))
print('max |GM - ratio of geometric means of bills|',max(abs(a-b) for _,a,b,_,_ in rowsE))
xs=[e[3] for e in rowsE]; ys=[e[4] for e in rowsE]
mx,my=st.mean(xs),st.mean(ys); cor=sum((x-mx)*(y-my) for x,y in zip(xs,ys))/math.sqrt(sum((x-mx)**2 for x in xs)*sum((y-my)**2 for y in ys))
print('ln(A/GM) vs (var ln num - var ln den)/2: corr',round(cor,2),' n',len(xs))
for e in rowsE[:4]+rowsE[-3:]: print('   ',e[0],round(e[3],3),round(e[4],3))
# sign of ln(A/GM) equals sign of variance gap?
print('sign agreement ln(A/GM) vs variance gap:',sum((a>0)==(b>0) for a,b in zip(xs,ys)),'of',len(xs))
