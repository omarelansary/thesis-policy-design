"""Phase 3.5, H1 repeated per tool: same task, same show_ tool, runs that finished its list against runs that stopped at a full page (versions 3 and 0 and default, all models)."""
import sys,glob,json,collections,multiprocessing
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C, ws17_pages as P
def one(j):
    (m,t,ok),f=j
    try: k,cut,n,g=P.one(((m,t),f))
    except Exception: return None
    return m,t,ok,[c[0] for c in cut if "__show_" in c[0]],None
if __name__=="__main__":
    ok={}; J=[]
    for l in open(C.P+"rq/ws16/live/steps.jsonl"):
        r=json.loads(l); ok[r["src"],r["m"],r["arm"],r["t"]]=r["ok"]
    A={"a1":"a1","pol":"v0","pol_nocon":"v0","m2_rabc":"v2","m3_rabk":"v3"}
    for run,src in(("runs-ws14","practice"),("runs-ws15","held1")):
        for f in glob.glob(f"{C.L}{run}/sc*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl"):
            d=f.split(run+"/")[1].split("/")[0]; t=f.split("/tasks/")[1].split("/")[0]; k=(src,d[2:4],A.get(d.split("-")[2]),t)
            if k in ok: J.append(((d[2:4],t,ok[k]),f))
    with multiprocessing.Pool(4) as p: R=[x for x in p.map(one,J,chunksize=8) if x]
    U=collections.defaultdict(lambda:[[],[]]); tools=collections.defaultdict(set)
    for m,t,o,c,_ in R: tools[t]|=set(c)
    for m,t,o,c,_ in R:
        for n in tools[t]: U[t,n][0 if n in c else 1].append(o)
    print(len(R),"runs")
    for h in("discovery","check"):
        Q=[(k,a,b) for k,(a,b) in U.items() if C.half(k[0])==h and len(a)>=2 and len(b)>=2]; print(h,"task-tool pairs",len(Q),"mean solved: list unfinished",round(sum(sum(a)/len(a) for _,a,_ in Q)/len(Q),2),"finished or not used",round(sum(sum(b)/len(b) for *_,b in Q)/len(Q),2))
        z=collections.defaultdict(list); [z[k[1]].append(sum(b)/len(b)-sum(a)/len(a)) for k,a,b in Q]; print("   ",sorted(((n,len(v),round(sum(v)/len(v),2)) for n,v in z.items()),key=lambda x:-x[1])[:9])
