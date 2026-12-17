import math
from statistics import NormalDist
z=NormalDist().inv_cdf
# smallest equivalence half-width (bill, % ; true effect 0, power .8, alpha .05 each side) a pool can support
# V = Vp + Vw/k; scenario DEFF 1.9 (D6 median 1.87, ICC .43 at cluster size 3); also DEFF 1.1 (min of D6 range)
pools={'train 90 tasks (30 sc.)':90,'train+dev 147 (49 sc.)':147,'dev 57 (19 sc.)':57,'test_normal 168 (56 sc.)':168,'test_challenge 417 (139 sc.)':417}
prof={'L':(.02,.13),'M':(.15,.25),'H':(.30,.50)}
print("pool | profile k=1 DEFF1.9 | k=3 DEFF1.9 | k=1 DEFF1.1")
for pn,N in pools.items():
    row=[]
    for pr,(vp,vw) in prof.items():
        for k,deff in ((1,1.9),(3,1.9),(1,1.1)):
            V=vp+vw/k
            d=(z(.95)+z(.9))*math.sqrt(V*deff/N)
            row.append(f"{pr}:{100*(1-math.exp(-d)):.0f}%")
    print(f"{pn:32s}", "  ".join(row))
