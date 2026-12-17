# Effect-size range for seeding in AppWorld-like short sessions. Pure stdlib. Units: fresh-input-token equivalents.
# Part A: closed form of calc/memory_seed.py (rev 4) re-implemented with its constants, but H = measured mean prompt (P1: 14,489 / 13,936), B = T requests of that prompt.
import random, statistics as st
W,O,Q,D=1.25,5.0,150,250
CORE,SEARCH=5,300
P=CORE*D+SEARCH
def net_per_session(m,h,T,r,K,H,mode='client'):
    s=((H+P)*r if mode=='client' else 0)+O*Q
    saving=s+(K-1)*D*(W+(T/2)*r)-D*r*((T-1)-T/2)
    cost=D*(W+(T-1)*r)
    return -(m*h*saving)+(m*(1-h)*cost)   # >0 = seeding costs; <0 = saves
def bill(T,H,cs=0.69,r=0.1):
    return T*(H*((1-cs)+cs*r)+O*Q)
print("PART A: calc/memory_seed.py formula, H=14,500 prompt tokens, r=0.1, client search; net change as % of the no-seed session bill (negative = saves)")
print("T  K  m  | h=0.14   0.27   0.50   0.90")
for T in (8,12):
  for K in (1,3):
    for m in (3,6):
      B=bill(T,14500)
      row=[100*net_per_session(m,h,T,0.1,K,14500)/B for h in (0.14,0.27,0.5,0.9)]
      print(f"{T:<3}{K:<3}{m:<3}| "+"  ".join(f"{x:6.1f}" for x in row))
print("h* at these settings:")
for T in (8,12):
  for K in (1,3):
    s=((14500+P)*0.1)+O*Q; sv=s+(K-1)*D*(W+(T/2)*0.1)-D*0.1*((T-1)-T/2); c=D*(W+(T-1)*0.1)
    print(T,K,round(c/(sv+c),3))
# Part B: Stage C empirical-ceiling model. Net = -c*rho + p*(m - n_need*rho)
random.seed(20261216)
def mc(rho_rng,m_rng,N=20000):
    out=[]
    for _ in range(N):
        c=random.uniform(0.10,0.26)       # oracle ceiling (A1-S/A1 never-capped: DS 0.85, gp 0.74) widened
        p=random.uniform(0.004,0.016)     # per unneeded definition, share of bill (+5 defs = +4 to 8% -> 0.8 to 1.6%)
        rho=random.uniform(*rho_rng); m=random.randint(*m_rng); need=3.7
        hits=min(m,rho*need)
        out.append(100*(-c*rho+p*(m-hits)))
    out.sort(); q=lambda x: out[int(x*len(out))]
    return q(0.05),q(0.5),q(0.95)
cases={"per-user memory, AppWorld chance level (rho .15-.35, m 4-8)":((0.15,0.35),(4,8)),
       "role memory like P1 pop6 (rho .25-.45, m 6)":((0.25,0.45),(6,6)),
       "good habit-gated per-user (rho .3-.6, m 2-4)":((0.3,0.6),(2,4)),
       "template/sibling memory (rho .9-1, m 3-5)":((0.9,1.0),(3,5)),
       "no benefit, seeds only (rho 0, m 3-6)":((0.0,0.0),(3,6))}
print("\nPART B: net bill change % (5th, median, 95th percentile of uniform draws over c, p, rho, m)")
for k,(a,b) in cases.items():
    print(f"{k:70s}", "%.1f %.1f %.1f"%mc(a,b))
