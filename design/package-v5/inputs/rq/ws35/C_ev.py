import sys; sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35")
from C_pair import *
L_="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/"
def ev(r):
    out=[]
    for l in open(L_+r["folder"]+"/events.jsonl"):
        x=json.loads(l)
        if x["task"]==r["task"]: out.append(x)
    return out
def pol(r):
    out=[]
    for l in open(L_+r["folder"]+"/trace/policy.jsonl"):
        x=json.loads(l)
        if x.get("task")==r["task"]: out.append(x)
    return out
if __name__=="__main__":
  C=collections.defaultdict(collections.Counter)
  for k,(a,b) in P.items():
   for nm,d in (("v5p",a),("v6",b)):
    for x,rs in d.items():
      r=rs[0]
      for e in ev(r):
        if e["type"]=="call" and "inner" in e and e["name"]=="tools__call":
            C[(k,x[0],nm)]["calls"]+=1
            if not e["shown_before"]: C[(k,x[0],nm)]["unshown call"]+=1
        if e["type"]=="program":
            for n,h in e["calls"]: C[(k,x[0],nm)]["prog:"+h]+=1
        if e["type"]=="call" and e["name"]=="tools__call" and e.get("error_text"): C[(k,x[0],nm)]["call error_text"]+=1
  for key,c in sorted(C.items()): print(key,dict(c))
