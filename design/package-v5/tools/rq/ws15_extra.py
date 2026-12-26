#!/usr/bin/env python3
"""WS15, counts made AFTER the results were seen (post hoc; offline; from stored logs). ws15_extra.py need|source|cart|stuck|gather|stop   (need before source)
  need    a needed tool = used without error in every successful run of the task (2 or more): is it in the start list, and what if not
  source  later tasks with memory, split by whether the session the memory came from was really solved (grade used for analysis only)
  cart    did the agent look at the cart before the first order
  stuck   4 or more steps in a row with exactly the same calls
  gather  Gather calls with a field Gather does not have
  stop    did the stop message ever fire after a successful change"""
import pathlib, sys
ROOT = str(pathlib.Path(__file__).resolve().parents[4])


def need():
    import glob,json,collections,re
    R=ROOT+"/design/package-v5/inputs/"; ST=json.load(open(R+"rq/ws15/stored.json")); P=json.load(open(R+"rq/ws15/plans/heldout-part1.json"))["tasks"]; MEM={m:json.load(open(R+f"rq/ws15/plans/mem-{n}-part1.json")) for m,n in (("ds","dsflash"),("gl","glmflash"),("gp","gptoss"))}
    def rd(f):
        first=last=None
        for l in open(f):
            last=l
            if first is None and "Real Task Instruction" in l: first=l
        if first is None: return None
        dec={(z.get("function") or z).get("name") for z in json.loads(first)["input"].get("tools") or []}; real=False; used=set(); pend={}
        for a in json.loads(last)["input"]["messages"]:
            if a.get("role")=="user" and "Real Task Instruction" in str(a.get("content")): real=True
            if real and a.get("role")=="assistant":
                for c in a.get("tool_calls") or []:
                    n=c["function"]["name"]
                    if n in("tools__call","tools__gather"):
                        q=re.search(r'"name":\s*"([^"]+)"',c["function"]["arguments"] or ""); n=q[1] if q else ""
                    pend[c["id"]]=n
            if real and a.get("role")=="tool":
                n=pend.get(a.get("tool_call_id"),""); c=str(a.get("content"))[:200]
                if "__" in n and not n.startswith(("supervisor__","tools__")) and not n.endswith("__login") and "Traceback" not in c and not c.startswith("error"): used.add(n)
        return dec,used
    D={}
    for m in ("ds","gl","gp"):
        for t in P:
            a=ST.get(f"{m}/{t}",{})
            for v in ("a1","v0"):
                if v in a:
                    h=glob.glob(f"{R}pilot/local/runs-rq-heldout/{a[v]['tag']}/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl"); r=rd(h[0]) if h else None
                    if r: D[m,t,v]=(*r,a[v]["ok"])
            h=glob.glob(f"{R}pilot/local/runs-ws15/sc{m}-*/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl"); d=h[0].split("/experiments/")[0]; r=rd(h[0])
            if r: D[m,t,"v3"]=(*r,bool(json.load(open(d+"/evaluation.json"))["individual"].get(t,{}).get("success")))
    need={}
    for t in P:
        S=[x[1] for k,x in D.items() if k[1]==t and x[2]]
        if len(S)>=2: need[t]=set.intersection(*S)
    print("tasks with 2 or more successful runs:",len(need),"of 141; needed tools per task",round(sum(map(len,need.values()))/len(need),1))
    json.dump({t:sorted(v) for t,v in need.items()},open(ROOT+"/design/package-v5/inputs/rq/ws15/live/need.json","w"))
    for m in ("ds","gl","gp"):
        for v in ("v0","v3"):
            for g in ("first","later","all"):
                K=[t for t in need if (m,t,v) in D and need[t] and (g=="all" or (t.endswith("_1"))==(g=="first"))]
                mis=[t for t in K if need[t]-D[m,t,v][0]]; ok=[t for t in K if t not in mis]
                nu=[t for t in mis if (need[t]-D[m,t,v][0])-D[m,t,v][1]]
                print(m,v,g,"tasks",len(K),"| a needed tool missing from the list",len(mis),f"({len(mis)/len(K):.0%})","| solved: list complete",f"{sum(D[m,t,v][2] for t in ok)}/{len(ok)} = {sum(D[m,t,v][2] for t in ok)/max(1,len(ok)):.0%}","missing",f"{sum(D[m,t,v][2] for t in mis)}/{len(mis)} = {sum(D[m,t,v][2] for t in mis)/max(1,len(mis)):.0%}","| never called the missing tool",len(nu))
    print("\nper lost task (v0 solved): needed tools missing from version 3's list")
    W=json.load(open(R+"rq/ws15/results.json"))
    for m in ("ds","gl","gp"):
        for t in W[m]["lost to v0"]:
            x=need.get(t); print(m,t,"no measure" if x is None else sorted(x-D[m,t,"v3"][0]), "" if x is None else "| v0's list lacked "+str(sorted(x-D[m,t,"v0"][0])),"| memory" if t in MEM[m] else "| no memory")
        G=[t for t in need if (m,t,"v3") in D and (m,t,"v0") in D and D[m,t,"v3"][2] and not D[m,t,"v0"][2]]
        print(m,"won against v0: lacked in v3",sum(bool(need[t]-D[m,t,"v3"][0]) for t in G),"lacked in v0",sum(bool(need[t]-D[m,t,"v0"][0]) for t in G),"of",len(G))


def source():
    import json,glob,collections,random,sys
    R=ROOT+"/design/package-v5/inputs/"; ST=json.load(open(R+"rq/ws15/stored.json")); N=json.load(open(ROOT+"/design/package-v5/inputs/rq/ws15/live/need.json"))
    new={}
    for m in ("ds","gl","gp"):
        for d in glob.glob(f"{R}pilot/local/runs-ws15/sc{m}-*"):
            for t,e in json.load(open(d+"/evaluation.json"))["individual"].items(): new[m,t]=bool(e.get("success"))
    for m,n in (("ds","dsflash"),("gl","glmflash"),("gp","gptoss")):
        M=json.load(open(R+f"rq/ws15/plans/mem-{n}-part1.json")); G=collections.defaultdict(list)
        for t,e in M.items():
            s=ST.get(f"{m}/{e['source']}",{}).get("v0"); a=ST.get(f"{m}/{t}",{}).get("v0")
            if s is None or a is None or (m,t) not in new: continue
            lack=(set(N[t])-set(e["tools"])) if t in N else None
            G["source solved" if s["ok"] else "source WRONG"].append((t,a["ok"],new[m,t],lack))
        for k,v in sorted(G.items()):
            w=[x for x in v if x[3] is not None]
            print(m,k,"later tasks",len(v),"| solved v0",sum(x[1] for x in v),"v3",sum(x[2] for x in v),"| won",sum(x[2] and not x[1] for x in v),"lost",sum(x[1] and not x[2] for x in v),"| memory lacks a needed tool",f"{sum(bool(x[3]) for x in w)}/{len(w)}")
            if k=="source WRONG": print("     lost with missing tool:",[(x[0],sorted(x[3])) for x in w if x[1] and not x[2] and x[3]])


def cart():
    import glob,json,sys,re,collections
    R=ROOT+"/design/package-v5/inputs/"
    def msgs(f):
        last=None
        for l in open(f): last=l
        x=json.loads(last); return x["input"]["messages"], [ (z.get("function") or z).get("name") for z in x["input"].get("tools") or []]
    def names(c):
        n,a=c["function"]["name"],c["function"]["arguments"] or ""
        if n=="tools__call":
            try: j=json.loads(a); return [(j.get("name"),json.dumps(j.get("arguments")))]
            except ValueError: return [(n,a)]
        if n=="tools__gather":
            try: return [(z.get("name"),json.dumps(z.get("arguments"))) for z in json.loads(a).get("calls",[])] or [(n,a)]
            except Exception: return [(n,a)]
        return [(n,a)]
    def look(f):
        ms,dec=msgs(f); real=False; seen=False; cl=False
        for a in ms:
            if a.get("role")=="user" and "Real Task Instruction" in str(a.get("content")): real=True
            if real and a.get("role")=="assistant":
                for c in a.get("tool_calls") or []:
                    for n,ar in names(c):
                        if n=="amazon__show_cart": seen=True
                        if n=="amazon__clear_cart" or "clear_cart_first" in (ar or "") and "true" in ar.lower(): cl=True
                        if n=="amazon__place_order": return ("looked" if seen else "cleared unseen" if cl else "neither", "show_cart declared" if "amazon__show_cart" in dec else "not declared")
        return None
    ST=json.load(open(R+"rq/ws15/stored.json")); rows=[]
    def add(src,m,arm,t,f,ok): 
        r=look(f)
        if r: rows.append((src,m,arm,t,*r,ok))
    P=json.load(open(R+"rq/ws15/plans/heldout-part1.json"))["tasks"]
    for m in ("ds","gl","gp"):
        for t in P:
            a=ST.get(f"{m}/{t}",{})
            for v in ("a1","v0"):
                if v in a:
                    for f in glob.glob(f"{R}pilot/local/runs-rq-heldout/{a[v]['tag']}/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl"): add("held",m,v,t,f,a[v]["ok"])
            for f in glob.glob(f"{R}pilot/local/runs-ws15/sc{m}-*/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl"):
                e=json.load(open(f.split("/experiments/")[0]+"/evaluation.json"))["individual"]; add("held",m,"v3",t,f,bool(e.get(t,{}).get("success")))
        for f in glob.glob(f"{R}pilot/local/runs-ws14/sc{m}-*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl"):
            d=f.split("/experiments/")[0]; tag=d.split("/")[-1]; t=f.split("/tasks/")[1].split("/")[0]; arm=tag.split("-")[2]
            try: e=json.load(open(d+"/evaluation.json"))["individual"]
            except Exception: continue
            add("practice",m,arm,t,f,bool(e.get(t,{}).get("success")))
    G=collections.defaultdict(list)
    for s,m,arm,t,l,d,ok in rows: G[s,m,arm].append((l,d,ok))
    for k,v in sorted(G.items()):
        c=collections.Counter(z[0] for z in v); n=len(v)
        print(k,"runs with an order",n,"| looked",c["looked"],"| cleared unseen",c["cleared unseen"],"| neither",c["neither"],f"({c['neither']/n:.0%})","| solved when looked",f"{sum(z[2] for z in v if z[0]=='looked')}/{c['looked']}","neither",f"{sum(z[2] for z in v if z[0]=='neither')}/{c['neither']}","| show_cart declared",sum(z[1]=="show_cart declared" for z in v))


def stuck():
    import glob,json,re,collections,sys
    R=ROOT+"/design/package-v5/inputs/"; ST=json.load(open(R+"rq/ws15/stored.json")); P=json.load(open(R+"rq/ws15/plans/heldout-part1.json"))["tasks"]
    def nz(a):
        try: return json.dumps(json.loads(a or "{}"),sort_keys=True)
        except ValueError: return a
    def scan(f):
        for l in open(f): last=l
        x=json.loads(last); ms=x["input"]["messages"]; dec={(z.get("function") or z).get("name") for z in x["input"].get("tools") or []}; real=False; steps=[]; txt=[]
        ms=ms+([x["output"]["choices"][0]["message"]] if (x.get("output") or {}).get("choices") else [])
        for a in ms:
            if a.get("role")=="user" and "Real Task Instruction" in str(a.get("content")): real=True; continue
            if real and a.get("role")=="assistant": steps.append(tuple(sorted((c["function"]["name"],nz(c["function"]["arguments"])) for c in a.get("tool_calls") or []))); txt.append(str(a.get("content") or ""))
        best=(1,0); i=0
        while i<len(steps):
            j=i
            while j+1<len(steps) and steps[j+1]==steps[i] and steps[i]: j+=1
            best=max(best,(j-i+1,i)); i=j+1
        n,i=best
        if n<4: return None
        named=set(); [named.update(re.findall(r"\b([a-z_]+__[a-z_]+)\b",t)) for t in txt[i:i+n]]
        return dict(n=n,tools=sorted({c[0] for c in steps[i]}),left=i+n<len(steps),named_not_declared=sorted(z for z in named if z not in dec),after=[c[0]+(":"+str(re.findall(r'"name": "([^"]+)"',c[1])) if c[0]=="tools__call" else "") for c in (steps[i+n] if i+n<len(steps) else ())])
    G=collections.defaultdict(list); N=collections.Counter()
    def add(k,t,f,ok):
        N[k]+=1; r=scan(f)
        if r: G[k].append((t,ok,r))
    for m in ("ds","gl","gp"):
        for t in P:
            a=ST.get(f"{m}/{t}",{})
            for v in ("a1","v0"):
                if v in a:
                    for f in glob.glob(f"{R}pilot/local/runs-rq-heldout/{a[v]['tag']}/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl"): add(("held",m,v),t,f,a[v]["ok"])
        for run,s in (("runs-ws15","held"),("runs-ws14","practice")):
            for f in glob.glob(f"{R}pilot/local/{run}/sc{m}-*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl"):
                d=f.split("/experiments/")[0]; arm=re.search(r"-(a1|pol_nocon|pol|m2_rabc|m3_rabk)-",d.split("/")[-1])
                t=f.split("/tasks/")[1].split("/")[0]
                try: ok=bool(json.load(open(d+"/evaluation.json"))["individual"].get(t,{}).get("success"))
                except Exception: ok=None
                add((s,m,arm[1] if arm else d.split("/")[-1]),t,f,ok)
    for k in sorted(N):
        v=G[k]; print(k,"runs",N[k],"| stuck",len(v),"| left again",sum(z[2]["left"] for z in v),"| solved",sum(bool(z[1]) for z in v))
        if k[2]!="a1" or k[1]!="gl":
            for t,ok,r in v: print("     ",t,"solved" if ok else "failed",r["n"],"steps",r["tools"][:4],"| left" if r["left"] else "| never left","| names:",r["named_not_declared"][:3],"| then:",r["after"][:3])


def gather():
    import glob,json,collections,re
    R=ROOT+"/design/package-v5/inputs/"; OK={"name","arguments","for_each","all_pages","fields"}
    T=collections.Counter()
    for run in ("runs-ws14","runs-ws15"):
        for f in sorted(glob.glob(f"{R}pilot/local/{run}/sc*-m[23]_*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")+glob.glob(f"{R}pilot/local/{run}/sc*m[23]_rab*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")):
            if f in T: continue
            T[f]=1; m=re.search(r"/sc(ds|gl|gp)",f)[1]; d=f.split("/experiments/")[0]; t=f.split("/tasks/")[1].split("/")[0]
            for l in open(f): last=l
            ms=json.loads(last)["input"]["messages"]; res={a.get("tool_call_id"):str(a.get("content")) for a in ms if a.get("role")=="tool"}; real=False
            for a in ms:
                if a.get("role")=="user" and "Real Task Instruction" in str(a.get("content")): real=True
                if not real or a.get("role")!="assistant": continue
                for c in a.get("tool_calls") or []:
                    if c["function"]["name"]!="tools__gather": continue
                    T[run,m,"gather calls"]+=1
                    try: j=json.loads(c["function"]["arguments"])
                    except ValueError: T[run,m,"unreadable"]+=1; continue
                    x={k:v for k,v in j.items() if k not in OK}
                    if x:
                        T[run,m,"unknown field"]+=1; r=res.get(c["id"],""); k=[z for z in x if x[z] not in (None,{},[],"",False)]
                        try: ok=json.load(open(d+"/evaluation.json"))["individual"][t]["success"]
                        except Exception: ok=None
                        if k: print(run,m,d.split("-")[-2] if 0 else re.search(r"m[23]_\w+",d)[0],t,"solved" if ok else "failed",{z:x[z] for z in k},"| named in the answer:",any(z in r[-400:] for z in k),"| answer:",r[:60].replace("\n"," "))
    print({k:v for k,v in T.items() if isinstance(k,tuple)})


def stop():
    import glob,json,re,collections
    R=ROOT+"/design/package-v5/inputs/pilot/local/"; C=collections.Counter(); L=[]
    for run in ("runs-ws14","runs-ws15"):
        for f in glob.glob(f"{R}{run}/sc*rab*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl"):
            for l in open(f): last=l
            ms=json.loads(last)["input"]["messages"]; m=re.search(r"/sc(ds|gl|gp)",f)[1]; t=f.split("/tasks/")[1].split("/")[0]; d=f.split("/experiments/")[0]
            for i,a in enumerate(ms):
                if a.get("role")=="user" and "brought nothing new" in str(a.get("content")):
                    calls=[];j=i-1;n=0
                    while j>0 and n<3:
                        if ms[j].get("role")=="assistant": n+=1; calls+=[(c["id"],c["function"]["name"]+" "+(c["function"]["arguments"] or "")) for c in ms[j].get("tool_calls") or []]
                        j-=1
                    rs={x.get("tool_call_id"):str(x.get("content")) for x in ms[j:i] if x.get("role")=="tool"}
                    w=[(q,rs.get(k,"")) for k,q in calls if not re.search(r"__(show|search)_|tools__search|tools__gather|__login",q)]; good=[z for z in w if "Traceback" not in z[1] and not z[1].startswith(("error","Not run"))]
                    C[run,m,"messages"]+=1; C[run,m,"after a successful change"]+=bool(good)
                    if good: 
                        try: ok=json.load(open(d+"/evaluation.json"))["individual"][t]["success"]
                        except Exception: ok=None
                        L.append((run,m,re.search(r"m[23]_\w+",d)[0],t,"solved" if ok else "failed",good[0][0][:110],good[0][1][:70]))
    for k,v in sorted(C.items()): print(k,v)
    for x in L: print(x)


if __name__ == "__main__":
    f = dict(need=need, source=source, cart=cart, stuck=stuck, gather=gather, stop=stop).get(sys.argv[1] if len(sys.argv) > 1 else "")
    f() if f else sys.exit(__doc__)
