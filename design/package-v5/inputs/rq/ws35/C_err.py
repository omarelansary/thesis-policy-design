import sys; sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35")
from C_view3 import *
def classify(t):
    # t is the result block text of one interaction
    if "Execution failed" not in t: return None
    if "status code is 401" in t: return "401 not logged in / wrong token or login name"
    if "status code is 422" in t: return "422 wrong or missing argument value"
    if "Unexpected parameter" in t: return "unexpected parameter (wrong argument name)"
    if "status code is 4" in t or "status code is 5" in t: return "other 4xx/5xx"
    if "Syntax error" in t: return "syntax error in program"
    if "not allowed: sys" in t or "module is not allowed" in t or "Usage of the following module" in t: return "forbidden module in program"
    if "KeyError" in t or "TypeError" in t or "IndexError" in t or "NameError" in t or "ValueError" in t or "AttributeError" in t: return "python error in program"
    if "Not run yet" in t: return "held back (check, not an error)"
    return "other"
def run_err(r):
    c=collections.Counter()
    for n,t in inter(r):
        k=classify(t)
        if k: c[k]+=1
    return c
if __name__=="__main__":
    import pickle
    out={}
    for k,(a,b) in P.items():
        for nm,d in (("v5p",a),("v6",b)):
            for x,rs in d.items():
                out[(k,x[0],x[1],nm)]=dict(run_err(rs[0]))
    pickle.dump(out,open("/tmp/claude-1000/s/381466899023/scratchpad/C_err.pkl","wb"))
    tot=collections.defaultdict(collections.Counter); n=collections.Counter()
    for (k,m,t,nm),c in out.items():
        tot[(k,m,nm)].update(c); n[(k,m,nm)]+=1
    cl=sorted({kk for c in tot.values() for kk in c})
    for key in sorted(tot):
        print(key,n[key],"total/task %.2f"%(sum(tot[key].values())/n[key]),{kk[:14]:round(tot[key][kk]/n[key],2) for kk in cl if tot[key][kk]})
