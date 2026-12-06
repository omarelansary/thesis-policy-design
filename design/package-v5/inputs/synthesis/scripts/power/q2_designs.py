import sys,math
sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/power')
from nisize import *
ZZ8=(Z975+Z80)**2; ZZ9=(Z975+Z90)**2
profiles={'DS-H (A0-measured: Vp .050, Vw .027)':(0.050,0.027),
          'PC s=.9 pooled (Vp .0265, Vw .110)':(0.0265,0.110),
          'PC s=.7 pooled (Vp .060, Vw .257)':(0.0602,0.257),
          'DS-PS (Vp .086, Vw .043)':(0.086,0.043)}
def n_rep(Vp,Vw,k,m,deffp=1.0,deffw=1.0,zz=ZZ8): return zz*(deffp*Vp+deffw*Vw/k)/m**2+Z975**2/2
print("== exact vs normal at k=1 for DS-H single-run d=Vp+Vw=.077 (pure discordance), m=.05/.075/.10")
for m in (.05,.075,.10): print(m,'normal',round(size_normal(m,.077)),'exact',size_exact(m,.077))
print("\n== A. tasks needed (power .8, one-sided .025, normal approx incl. +z^2/2) by profile, k, margin; DEFF_p=DEFF_w=1")
for pn,(Vp,Vw) in profiles.items():
    print(pn)
    for m in (.05,.075,.10):
        print(f"  m={m}: "+"  ".join(f"k={k}:{n_rep(Vp,Vw,k,m):.0f}" for k in (1,2,3,5,10))+f"  k=inf:{n_rep(Vp,Vw,10**9,m):.0f}")
print("\n== B. effect of the clustering convention: PC multiplies everything by 1.4; here DEFF only on persistent part (DEFF_p=1.4 or 2.0), run noise unclustered. m=.05 power .8, profile PC s=.9")
Vp,Vw=0.0265,0.110
for k in (1,3,5,10):
    print(f"  k={k}: PC (1.4 x all) {n_rep(Vp,Vw,k,.05,1.4,1.4):.0f}; DEFF_p 1.4 only {n_rep(Vp,Vw,k,.05,1.4,1.0):.0f}; DEFF_p 2.0 only {n_rep(Vp,Vw,k,.05,2.0,1.0):.0f}; none {n_rep(Vp,Vw,k,.05):.0f}")
print("\n== C. fixed-pool (finite-population) estimand: all N pool tasks run, k runs/arm; var=Vw/(N k) (+ Vp(1/n-1/N) if n<N). smallest k for power .8 (and .9)")
for pn,(Vp,Vw) in profiles.items():
    for N in (57,132,147,168,315):
        row=[]
        for m in (.05,.075,.10):
            k8=ZZ8*Vw/(N*m**2); k9=ZZ9*Vw/(N*m**2)
            row.append(f"m={m}: k>={k8:.1f} (.9: {k9:.1f})")
        print(f"  {pn[:22]:22s} N={N}: "+" | ".join(row))
print("\n== D. requests (both arms contemporaneous, 29.6 per task-run pair, +9% retries; measured pair ~24.9 successful +7% 429 rows ~26.8 )")
def req(n,k,per=29.6,retry=1.09): return n*k*per*retry
print("  examples:",{(n,k):round(req(n,k)) for n,k in ((147,1),(147,2),(147,3),(147,5),(132,3),(315,2),(315,3))})
print("  quota remaining ~21,700; 8 s pacing ~450/h theoretical, ~200/h observed")
