import sys; sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35")
from C_ev import *
C=collections.defaultdict(collections.Counter)
for k,(a,b) in P.items():
  if k!="108": continue
  for nm,d in (("v5p",a),("v6",b)):
    for x,rs in d.items():
      for e in ev(rs[0]):
        if e["type"]=="call": C[(x[0],nm)][(e["name"] if not e["name"].startswith("tools__") else e["name"], e.get("route"), bool(e.get("error_text")))]+=1
for key,c in sorted(C.items()):
    print(key); 
    for kk,v in c.most_common(8): print("   ",kk,v)
