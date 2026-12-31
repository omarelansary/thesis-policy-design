import sys; sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35")
from C_pair import *
a,b=P["108"]; excl={("gl","6ea6792_1"),("gl","6ea6792_3")}
av=lambda xs:sum(xs)/len(xs)
for m in ("ds","gl","gp"):
  for kind in ("first","later","all"):
    ks=[x for x in a if x[0]==m and x not in excl and (kind=="all" or (x[1].endswith("_1")==(kind=="first")))]
    f=lambda d,i:av([ (d[x][0]["bill"] if i is None else d[x][0]["parts"][i]) for x in ks])
    t=f(a,None);u=f(b,None)
    print(m,kind,len(ks),"v5p %.1f v6 %.1f d %.1f (%.0f%%)"%(t,u,u-t,100*(u/t-1)),"parts d pred %.1f start %.1f(once %.1f rep %.1f) new %.1f(+rep %.1f) out %.1f"%(f(b,0)-f(a,0),(f(b,1)+f(b,2))-(f(a,1)+f(a,2)),f(b,1)-f(a,1),f(b,2)-f(a,2),(f(b,3)+f(b,4))-(f(a,3)+f(a,4)),f(b,4)-f(a,4),f(b,5)-f(a,5)),"req %.1f->%.1f"%(av([a[x][0]["requests"] for x in ks]),av([b[x][0]["requests"] for x in ks])))
# solved by first/later all models
for kind in ("first","later"):
  for m in ("ds","gl","gp"):
    ks=[x for x in a if x[0]==m and (x[1].endswith("_1")==(kind=="first"))]
    print("solved",m,kind,len(ks),sum(a[x][0]["solved"] for x in ks),sum(b[x][0]["solved"] for x in ks))
