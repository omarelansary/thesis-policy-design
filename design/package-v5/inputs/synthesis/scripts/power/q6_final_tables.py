import sys,math,random,collections
sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/power')
from common import *
from nisize import *
exec(open('/tmp/claude-1000/s/323883559803/scratchpad/power/q3_boot_components.py').read().split("for lab in ('DS H")[0])
ZZ=(1.959964+0.841621)**2
# 1. probability that the tasks required <= pool, DS-H profile, bootstrap of (Vp,Vw), power .8, normal approx (add exact inflation ~1.1-1.3 separately)
bs=boot('DS H(A0) vs stored A1',3000)
print("P(tasks needed <= pool) for H vs A1 on DeepSeek, DEFF_p=1 / 1.4, power .8, normal approx")
for m in (.05,.075,.10):
    for k in (1,3,10**6):
        for pool in (132,147):
            for deff in (1.0,1.4):
                p=sum(1 for a,b in bs if n_of(a,b,k,m,deff)<=pool)/len(bs)
                print(f"  m={m} k={'inf' if k>1000 else k} pool={pool} DEFF_p={deff}: P={p:.2f}",end='')
            print()
# 2. doc 19 section-4 rows recomputed: two arms (A1,S) contemporaneous, K0 optional one pass; requests per task-run: A1 14.8, S 14.8, K0 8.8, retries x1.09
print("\nDoc 19 rows, requests recomputed: (a) doc 19: 38.4*n*k*1.09 ; (b) two arms 29.6*n*k*1.09 ; (c) two arms k + K0 once 8.8*n*1.09")
rows=[(0.10,.7,5,124),(0.075,.9,3,124),(0.075,.9,5,127),(0.10,.9,2,91),(0.10,'mid',3,99),(0.10,'mid',2,127)]
for m,s,k,n in rows:
    a=38.4*n*k*1.09; b=29.6*n*k*1.09; c=(29.6*k+8.8)*n*1.09
    print(f"  m={m} s={s} k={k} n={n}: doc {a:,.0f} ({a/23300:.0%} of 23,300; {a/21669:.0%} of 21,669) | 2 arms {b:,.0f} ({b/21669:.0%}) | 2 arms+K0 once {c:,.0f} ({c/21669:.0%})")
# 3. scale mapping: RD margin -> RR and OR at baseline s
print("\nScale mapping of an absolute margin m at baseline success s: RR=(s-m)/s ; OR=((s-m)/(1-s+m))/(s/(1-s)) ; failure-ratio=(1-s+m)/(1-s)")
for s in (0.7,0.84,0.9):
    for m in (.05,.075,.10):
        print(f"  s={s} m={m}: RR {(s-m)/s:.3f}  OR {((s-m)/(1-s+m))/(s/(1-s)):.3f}  failure-rate ratio {(1-s+m)/(1-s):.2f}")
# 4. sample size needed on larger populations for DS-H profile (k, DEFF 1/1.4) -- tasks available vs needed
print("\nDS-H profile median parameters: pool of 315 (147+168 test_normal) and 732 (adding test_challenge 417 minus nothing): feasibility at m=.05 power .8")
Vp,Vw=0.050,0.027
for k in (1,2,3):
    need=ZZ*(Vp+Vw/k)/.05**2+1.92
    need14=ZZ*(1.4*Vp+Vw/k)/.05**2+1.92
    print(f"  k={k}: tasks needed {need:.0f} (DEFF_p 1.4: {need14:.0f}); requests two arms {need*k*29.6*1.09:,.0f}; {need14*k*29.6*1.09:,.0f}")
