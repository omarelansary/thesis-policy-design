import sys; sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35")
from C_pair import *
def avg(xs): return sum(xs)/len(xs)
for k,(a,b) in P.items():
  for m in ("ds","gl","gp"):
    ks=[x for x in a if x[0]==m]
    for nm,d in (("v5p",a),("v6",b)):
      c=lambda key:avg([d[x][0]["counts"].get(key,0) for x in ks])
      print(k,m,nm,"pred calls %.2f pred tokens %.0f start %.0f searches %.2f calls %.2f programs %.2f errors %.2f notrun %.2f asked %.2f req %.1f"%(c("predictions"),c("prediction text"),c("start text"),c("searches"),c("calls"),c("programs"),c("errors"),c("not run"),c("asked by name"),avg([d[x][0]["requests"] for x in ks])))
    # trimmed
    dif=sorted(ks,key=lambda x:b[x][0]["bill"]-a[x][0]["bill"]); tr=dif[5:-5]
    print("   trimmed(5 each side) n",len(tr),"bill d %.1f"%avg([b[x][0]["bill"]-a[x][0]["bill"] for x in tr]),"parts d",[round(avg([b[x][0]["parts"][i]-a[x][0]["parts"][i] for x in tr]),2) for i in range(6)])
    print("   median parts d",[round(S.median([b[x][0]["parts"][i]-a[x][0]["parts"][i] for x in ks]),2) for i in range(6)])
