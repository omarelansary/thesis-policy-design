"""Module D, what safeguards from published work would have done on the fit test (offline, after the results were seen; no model request). Prints building cost and simulated bills."""
import json,sys,random,statistics as st,pathlib
Q=str(pathlib.Path(__file__).resolve().parent); sys.path.insert(0,Q)
import ws8_memory as M, ws10_analyze as Z
W=Z.W.parent/"ws11"; T,_=Z.load(Z.RUNS,Z.W/"rescore.json")
b=lambda a:a["prompt"]-.92*(a["cached"] or 0)+4*a["completion"]
for t in ("530b157_1","530b157_2","530b157_3","22cc237_1","22cc237_2","4ec8de5_1","4ec8de5_2","4ec8de5_3"): print(t,"|",M.instr(t))
sc=lambda t:t.split("_")[0]
def ci(rows):
    S={}
    for t,x,y in rows:S.setdefault(sc(t),[]).append((x,y))
    k=sorted(S);r=random.Random(1);o=[]
    for _ in range(2000):
        q=[p for _ in k for p in S[r.choice(k)]];o.append(sum(p[0] for p in q)/sum(p[1] for p in q))
    o.sort();return [round(v,3) for v in (sum(x for _,x,_ in rows)/sum(y for *_,y in rows),o[50],o[1949])]
for mt in ("dsflash","glmflash"):
    m={v:k for k,v in Z.FULL.items()}[mt]
    P=json.load(open(W/f"programs/{mt}.json"));A=json.load(open(W/f"fit-{mt}.json"))
    full={t:T[m,t]["m2_rabc"] for t in A}
    c={k:sum(b(r) for r in v["rounds"]) for k,v in P.items()}; tot=sum(c.values())
    out=sum(4*r["completion"] for v in P.values() for r in v["rounds"])
    print("\n==",mt,"build total",round(tot),"mean",round(tot/45),"median",round(st.median(c.values())),"output share",round(out/tot,2))
    top=sorted(c,key=c.get,reverse=True)[:6];print(" dearest",[(k,round(c[k]),P[k]["kept"],len(P[k]["rounds"])) for k in top],"share of top 6",round(sum(c[k] for k in top)/tot,2))
    print(" not kept: cost share",round(sum(c[k] for k in P if not P[k]["kept"])/tot,2))
    fr=sum(len(v["rounds"])==1 and v["kept"] for v in P.values());print(" first draft kept",fr,"after repair",sum(len(v["rounds"])>1 and v["kept"] for v in P.values()))
    used={t for t,a in A.items() if a["fits"] and a["ran"]}
    never=[k for k in P if P[k]["kept"] and not any(A[t]["program"]==k for t in used)];print(" kept but never used",len(never),"cost share",round(sum(c[k] for k in never)/tot,2))
    # gain by own kind
    save={}
    for t in used: save[A[t]["program"]]=save.get(A[t]["program"],0)+full[t]["bill"]-b(A[t])
    for t in A:
        if t not in used and A[t]["program"]: save[A[t]["program"]]=save.get(A[t]["program"],0)-b(A[t])
    print(" programs that paid back within the test",sum(save.get(k,0)>c[k] for k in P),"of",len(P))
    def sim(name,use):
        rows=[(t,b(A[t])+(0 if use(t) else full[t]["bill"]),full[t]["bill"]) for t in A]
        u=[t for t in used if use(t)]; w=[t for t in u if not A[t]["right"]]
        ok=sum(bool(A[t]["right"]) if t in u else full[t]["ok"] for t in A)
        r=ci(rows);print(f" {name:34s} used {len(u):2d} wrong {len(w)} solved {ok} v2 {sum(full[t]['ok'] for t in A)} bill {r} with building {(sum(x for _,x,_ in rows)+tot)/sum(y for *_,y in rows):.2f}")
    sim("model decides",lambda t:t in used)
    def second(t):
        if t not in used: return False
        p=A[t]["program"]; prev=[s for s in A if A[s]["program"]==p and s in used and s<t]
        return any(A[s]["right"] for s in prev) and all(A[s]["right"] for s in prev)
    sim("trial run first (shadow)",second)
    import re
    rf=lambda c:bool(re.search(r"re\.(findall|search|finditer|match)",c)); pay=lambda c:bool(re.search(r"create_transaction|create_payment_request|place_order",c))
    risky={k for k,v in P.items() if rf(v.get("code") or "") and pay(v.get("code") or "")};print(" free text and money:",sorted(risky),"kept",[k for k in risky if P[k]["kept"]])
    sim("refuse free text + money",lambda t:t in used and A[t]["program"] not in risky)
    sim("refuse all money",lambda t:t in used and not pay((P[A[t]["program"]].get("code") or "")))
    # repeats needed
    s1=[full[t]["bill"] for t in used];print(" mean v2 bill on used",round(st.mean(s1)),"request",round(st.mean(b(a) for a in A.values())))
