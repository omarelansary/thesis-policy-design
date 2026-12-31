import sys; sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35")
from C_pair import *
for k,(a,b) in P.items():
  n1=n2=0
  for x in sorted(a):
    s1,s2=a[x][0]["solved"],b[x][0]["solved"]
    if s1!=s2:
      w="v5p only" if s1 else "v6 only"
      if s1: n1+=1
      else: n2+=1
      r=(a if not s1 else b)[x][0]; l=(b if not s1 else a)[x][0]
      print(k,x[0],x[1],w,"| bill v5p %.1f v6 %.1f | req %d/%d | fail(lost run):"%(a[x][0]["bill"],b[x][0]["bill"],a[x][0]["requests"],b[x][0]["requests"]),(a if s1==0 else b)[x][0]["failed checks"][:2], "ended",(a if s1==0 else b)[x][0]["ended"],"err",a[x][0]["counts"].get("errors"),b[x][0]["counts"].get("errors"))
  print(k,"v5p only",n1,"v6 only",n2)
