import sys; sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35")
from C_ev import *
a,b=P["30"]
av=lambda xs:sum(xs)/len(xs)
for excl in (False,True):
 for m in ("ds","gl","gp","all"):
  ks=[x for x in L if (m=="all" or x[0]==m) and not (excl and x[1].startswith("76f2c72"))]
  d=[b[x][0]["bill"]-L[x][0]["bill"] for x in ks]
  c=lambda D,f:av([f(D[x][0]) for x in ks])
  print("excl PDF" if excl else "all",m,len(ks),"lean %.1f step %.1f v5p %.1f"%(c(L,lambda r:r["bill"]),c(b,lambda r:r["bill"]),c(a,lambda r:r["bill"])),"step cheaper in %d, dearer %d, median %.1f"%(sum(v<0 for v in d),sum(v>0 for v in d),S.median(d)),
   "req lean %.1f step %.1f"%(c(L,lambda r:r["requests"]),c(b,lambda r:r["requests"])),"prog %.2f %.2f"%(c(L,lambda r:r["counts"].get("programs",0)),c(b,lambda r:r["counts"].get("programs",0))),"calls %.1f %.1f"%(c(L,lambda r:r["counts"].get("calls",0)),c(b,lambda r:r["counts"].get("calls",0))),"out tok %.0f %.0f"%(c(L,lambda r:r["output tokens"]),c(b,lambda r:r["output tokens"])),"solved %d %d v5p %d"%(sum(L[x][0]["solved"] for x in ks),sum(b[x][0]["solved"] for x in ks),sum(a[x][0]["solved"] for x in ks)))
print("lean vs step solved discord")
for x in sorted(L):
  s1,s2=L[x][0]["solved"],b[x][0]["solved"]
  if s1!=s2: print(x,"lean" if s1 else "step","only; bill lean %.1f step %.1f req %d/%d; v5p solved %d"%(L[x][0]["bill"],b[x][0]["bill"],L[x][0]["requests"],b[x][0]["requests"],a[x][0]["solved"]))
