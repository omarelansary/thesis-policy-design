"""Phase 3.5 (AUTH-098), number 7: does a sentence end the loop, without changing the list? The 7 looping GLM runs at the second and third repeat; the last tool answer (the refusal or the repeated answer) gets one more general sentence.
  NOTE  "If you meant another tool: a tool that is not in your function list cannot be called by its name; run it with tools__call and its name, or find it with tools__search."
Compare: as it is 0 of 14 (ws17_loopstart.py), tools added to the list 11 of 14.
Prediction written before: at least 7 of 14 leave the loop."""
import json,sys,collections,concurrent.futures as cf
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_or as X, ws17_or_names as N, ws17_loopstart_states as L
S=" If you meant another tool: a tool that is not in your function list cannot be called by its name; run it with tools__call and its name, or find it with tools__search."
def ask(s):
    t,n,x,key=s; ms=[dict(q) for q in x["messages"]]; i=max(i for i,q in enumerate(ms) if q.get("role")=="tool"); ms[i]["content"]=str(ms[i]["content"])+"\n"+S.strip()
    r=X.post("gl","scads",ms,x["tools"]); c=r.get("calls",[]); return t,n,r.get("err") or("same step" if N.key(c)==key else "no call" if not c else "through tools__call" if any(a=="tools__call" for a,_ in c) else "searches" if any(a=="tools__search" for a,_ in c) else "other step"),[(a,b[:70]) for a,b in c][:2]
with cf.ThreadPoolExecutor(7) as p: O=list(p.map(ask,L.st((2,3))))
json.dump(O,open(X.B+"rq/ws17/live-loopnote.json","w"),indent=1); print(dict(collections.Counter(o[2] for o in O))); [print("  ",*o) for o in O]
