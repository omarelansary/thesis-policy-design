"""Variance, correlation and discordance of the per-task AppWorld vectors (lead, AUTH-071 amendment 1, R3-A2). Run from the repository root after extract_aw_vectors.py:  python3 -I design/package-v5/tools/aw_vector_variance.py. Bill proxy: fresh + cache_write + 0.1*cache_read + 5*output (token units, not money). Content-free."""
import csv,math,collections,statistics as st,random,json,sys
R=list(csv.DictReader(open('design/package-v5/inputs/d6/aw-vectors/aw-per-task-vectors.csv')))
def bill(x,r=0.1,w=1.0,o=5.0):
    return int(x['fresh_input'])+w*int(x['cache_write'])+r*int(x['cache_read'])+o*int(x['output'])
D=collections.defaultdict(dict)
for x in R:
    D[(x['study'],x['model'],x['design'],x['pass'])][x['task']]=x
def pair(k1,k2):
    a,b=D[k1],D[k2]
    ts=[t for t in a if t in b and bill(a[t])>0 and bill(b[t])>0]
    lr=[math.log(bill(b[t])/bill(a[t])) for t in ts]
    la=[math.log(bill(a[t])) for t in ts]; lb=[math.log(bill(b[t])) for t in ts]
    n=len(ts)
    ma,mb=st.mean(la),st.mean(lb)
    cov=sum((x-ma)*(y-mb) for x,y in zip(la,lb))/(n-1)
    rho=cov/(st.stdev(la)*st.stdev(lb)) if n>2 else None
    pa=[x['passed'] for x in (a[t] for t in ts)]; pb=[x['passed'] for x in (b[t] for t in ts)]
    disc=None
    if pa[0]!='' and pb[0]!='':
        disc=sum(1 for p,q in zip(pa,pb) if p!=q)/n
    ratio=sum(bill(b[t]) for t in ts)/sum(bill(a[t]) for t in ts)
    return dict(n=n,sd_lr=st.stdev(lr),mean_lr=st.mean(lr),rho=rho,disc=disc,ratio_totals=ratio)
out={}
print("== repeat of the same design: pass 1 vs pass 2 (log-ratio SD per task; sigma_e = SD/sqrt2; rho = corr of log bills; disc = flip share)")
for key in sorted({k[:3] for k in D}):
    if key+('1',) in D and key+('2',) in D:
        r=pair(key+('1',),key+('2',)); out['repeat|'+'|'.join(key)]=r
        print(key, {k:(round(v,3) if v is not None else None) for k,v in r.items()}, 'sigma_e',round(r['sd_lr']/math.sqrt(2),3))
print("== arm vs A1 within a pass (per-task log ratio SD, rho, disc)")
for (s,m,d,p) in sorted(D):
    if d!='a1' and (s,m,'a1',p) in D:
        r=pair((s,m,'a1',p),(s,m,d,p)); out[f'arm|{s}|{m}|{d}|{p}']=r
        print((s,m,d,p),{k:(round(v,3) if v is not None else None) for k,v in r.items()})
json.dump(out,open('design/package-v5/inputs/d6/aw-vectors/variance.json','w'),indent=1)
