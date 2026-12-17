exec(open('effect.py').read().split("print(\"PART A")[0])
import math
print("slope of net bill change (percentage points of the session bill) per +0.10 of seed precision h, and h*; and the +-delta bill region expressed as |h-h*|")
for T in (8,12):
  for K in (1,3):
    for m in (3,6):
      B=bill(T,14500)
      n1=net_per_session(m,0.30,T,0.1,K,14500)/B; n0=net_per_session(m,0.20,T,0.1,K,14500)/B
      slope=(n1-n0)/0.10*100  # pp per unit h... per 1.0 of h
      s=((14500+P)*0.1)+O*Q; sv=s+(K-1)*D*(W+(T/2)*0.1)-D*0.1*((T-1)-T/2); c=D*(W+(T-1)*0.1)
      hs=c/(sv+c)
      print(f"T={T} K={K} m={m}: h*={hs:.2f}; {slope:6.1f} pp per 1.0 h ({slope/10:5.2f} pp per 0.1 h); |h-h*| for 3%,5%,10% bill: "+", ".join(f"{d/abs(slope)*100:.2f}" for d in (3,5,10)))
