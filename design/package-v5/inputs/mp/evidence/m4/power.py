import math, random
from statistics import NormalDist
N=NormalDist()
z=N.inv_cdf
def n_detect(V,deff,d,alpha=0.05,power=0.8):
    return (z(1-alpha/2)+z(power))**2*V*deff/d**2
def tost_power(se,d,theta,alpha=0.05):
    # two one-sided tests at alpha each; est ~ N(theta, se)
    zc=z(1-alpha)
    p1=N.cdf((d-theta)/se-zc)   # P(est+zc*se<d)
    p2=N.cdf((d+theta)/se-zc)   # P(est-zc*se>-d)
    return max(0.0,p1+p2-1)
def n_equiv(V,deff,d,theta=0.0,power=0.8):
    lo,hi=1.0,1e7
    for _ in range(80):
        mid=(lo+hi)/2
        if tost_power(math.sqrt(V*deff/mid),d,theta)>=power: hi=mid
        else: lo=mid
    return hi
D={'3%':-math.log(0.97),'5%':-math.log(0.95),'10%':-math.log(0.90)}
VS={'L (never-capped, DS-like) V=0.15':0.15,'M (pooled, D6 SD .64) V=0.40':0.40,'H (tail incl., DS-like) V=0.80':0.80}
S=3
print("DETECT a bill effect (two-sided .05, power .8), mean log ratio, k=1; sessions N (users U=N/3); DEFF by user ICC rho: S=3 -> rho .10 1.2, .25 1.5, .45 1.9")
for name,V in VS.items():
    for rho in (0.10,0.25,0.45):
        deff=1+(S-1)*rho
        print(f"{name:42s} rho={rho:.2f} DEFF={deff:.1f} | "+"  ".join(f"{k}: N={n_detect(V,deff,d):7.0f} U={n_detect(V,deff,d)/S:6.0f}" for k,d in D.items()))
print("\nEQUIVALENCE (TOST/ROPE +-delta, alpha .05 each side, power .8): true effect 0 | true effect delta/3")
for name,V in VS.items():
    for rho in (0.25,):
        deff=1+(S-1)*rho
        print(f"{name:42s} rho={rho:.2f} | "+"  ".join(f"{k}: N={n_equiv(V,deff,d):6.0f}/{n_equiv(V,deff,d,d/3):6.0f}" for k,d in D.items()))
print("\nEQUIVALENCE, M variance, rho by DEFF")
for rho in (0.10,0.25,0.45):
    deff=1+(S-1)*rho
    print(f"rho={rho:.2f} DEFF={deff:.1f} | "+"  ".join(f"{k}: N={n_equiv(0.40,deff,d):6.0f}" for k,d in D.items()))
print("\nRepeats k=2 (V = Vp + Vw/2) with split L .02/.13, M .15/.25, H .30/.50; rho .25; EQUIVALENCE true 0, N sessions (tasks) and total runs per arm")
for nm,(vp,vw) in {'L':(.02,.13),'M':(.15,.25),'H':(.30,.50)}.items():
    for k in (1,2,3):
        V=vp+vw/k; deff=1.5
        print(f"{nm} k={k} V={V:.3f} | "+"  ".join(f"{kk}: N={n_equiv(V,deff,d):6.0f} runs={k*n_equiv(V,deff,d):6.0f}" for kk,d in D.items()))
print("\nFactor-3.5 uncertainty on V (M, rho .25, equivalence true 0)")
for f in (1/3.5,1,3.5):
    print(f"V x{f:.2f}={0.4*f:.3f} | "+"  ".join(f"{kk}: N={n_equiv(0.4*f,1.5,d):6.0f}" for kk,d in D.items()))
print("\nMDE (detectable log effect, 80% power) for N sessions, M, rho .25: ")
for Nn in (60,100,150,300,600):
    mde=(z(.975)+z(.8))*math.sqrt(0.40*1.5/Nn)
    print(Nn, f"MDE {100*(1-math.exp(-mde)):.1f}% (L {100*(1-math.exp(-(z(.975)+z(.8))*math.sqrt(0.15*1.5/Nn))):.1f}%, H {100*(1-math.exp(-(z(.975)+z(.8))*math.sqrt(0.8*1.5/Nn))):.1f}%)")
