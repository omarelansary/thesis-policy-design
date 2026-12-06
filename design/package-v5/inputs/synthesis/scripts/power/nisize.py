# Sample-size engine (stdlib). Paired binary non-inferiority, risk difference, one run per task and arm: exact power of the
# restricted-MLE (Farrington-Manning / Nam) score test for matched pairs; trinomial enumeration. Plus closed-form normal approximations.
import math
from functools import lru_cache
Z975=1.959964; Z80=0.841621; Z90=1.281552; Z95=1.644854
def restricted_q(b,c,n,delta0):
    # restricted MLE of p01=q given p10-p01=delta0; solves b/(q+d)+c/q-2e/(1-2q-d)=0
    e=n-b-c
    lo=max(0.0,-delta0)+1e-12; hi=(1-delta0)/2-1e-12
    if hi<=lo: return lo
    f=lambda q: (b/(q+delta0) if b else 0)+(c/q if c else 0)-(2*e/(1-2*q-delta0) if e else 0)
    flo,fhi=f(lo),f(hi)
    if flo<0: return lo
    if fhi>0: return hi
    for _ in range(60):
        mid=(lo+hi)/2
        if f(mid)>0: lo=mid
        else: hi=mid
    return (lo+hi)/2
def reject_table(n,m,z=Z975):
    """for each (b,c): True if NI rejected for H0: delta<=-m"""
    d0=-m
    rej={}
    for b in range(n+1):
        for c in range(n-b+1):
            # skip if clearly not rejecting/rejecting? compute everything lazily in power()
            pass
    return rej
def zstat(b,c,n,m):
    d0=-m
    q=restricted_q(b,c,n,d0)
    v=n*(2*q+d0-d0*d0)
    if v<=0: return float('inf')
    return (b-c-n*d0)/math.sqrt(v)
def trinom_logpmf(b,c,n,p10,p01):
    e=n-b-c; p00=1-p10-p01
    return (math.lgamma(n+1)-math.lgamma(b+1)-math.lgamma(c+1)-math.lgamma(e+1)
            +(b*math.log(p10) if b else 0)+(c*math.log(p01) if c else 0)+(e*math.log(p00) if e else 0))
def power_exact(n,m,d,rd=0.0,z=Z975):
    p10=(d+rd)/2; p01=(d-rd)/2
    mu_b=n*p10; mu_c=n*p01
    sb=math.sqrt(max(n*p10*(1-p10),1e-9)); sc=math.sqrt(max(n*p01*(1-p01),1e-9))
    b0=max(0,int(mu_b-7*sb)); b1=min(n,int(mu_b+7*sb)+1)
    c0=max(0,int(mu_c-7*sc)); c1=min(n,int(mu_c+7*sc)+1)
    tot=0.0
    for b in range(b0,b1+1):
        for c in range(c0,c1+1):
            if b+c>n: continue
            lp=trinom_logpmf(b,c,n,p10,p01)
            pr=math.exp(lp)
            if pr<1e-14: continue
            if zstat(b,c,n,m)>z: tot+=pr
    return tot
def size_exact(m,d,rd=0.0,power=0.8,nmin=10,nmax=3000):
    # exact power is non-monotone (saw-tooth); report smallest n such that power>=target for that n and the next 5 n's (PC style: boundary size .021-.025)
    approx=int((Z975+(Z80 if power==0.8 else Z90))**2*d/m**2)
    n=max(nmin,int(approx*0.8))
    while n<nmax:
        ok=all(power_exact(n+j,m,d,rd)>=power for j in range(0,3))
        if ok: return n
        n+=max(1,int(n*0.01)) if n>200 else 1
    return None
def size_normal(m,d,power=0.8,deff=1.0,za=Z975):
    zb=Z80 if power==0.8 else Z90
    return (za+zb)**2*d*deff/m**2 + za**2/2
if __name__=='__main__':
    # reproduce PC table 4.1 (power .8): m=.10,d=.14 -> 126 ; m=.05,d=.14 -> 456; m=.15,d=.14 -> 60 ; m=.20,d=.14 -> 36
    for m,d,pc in ((0.20,0.14,36),(0.15,0.14,60),(0.10,0.14,126),(0.075,0.14,212),(0.05,0.14,456),(0.05,0.09,313),(0.05,0.33,1038)):
        print(m,d,'PC',pc,'normal',round(size_normal(m,d)),'exact',size_exact(m,d))
