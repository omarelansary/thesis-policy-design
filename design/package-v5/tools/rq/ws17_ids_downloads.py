"""Phase 3.5. ids: first refused id per run, listing tool of the SAME app in view / run, and was a tool of the same name in ANOTHER app run instead. downloads: is the left-over file the only reason for the failure, and why did the agent download. Version 3. Offline."""
import json,collections,sys,re,io,contextlib
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
with contextlib.redirect_stdout(io.StringIO()): import ws17_within as W
K=collections.Counter()
for (s,m,t),r in C.S.items():
    ran=set(); known=set(r["dec"]); done=False
    for st in r["steps"]:
        res={q["id"]:q["t"] for q in st["res"]}
        for c,n,a in st["calls"]:
            if n=="tools__call":
                z=re.search(r'"name":\s*"([^"]+)"',a); n=z[1] if z else "?"
            tx=res.get(c,"")
            if not tx.startswith("Execution failed"): ran.add(n); continue
            if re.search("does not (exist|belong)",tx) and not done:
                done=True; app=n.split("__")[0]; w=re.findall(r'"(\w+)_id"',a); f=lambda S,same:[d for y in w for d in S if re.search(rf"__(show|search)_(\w+_)?{y}(s|es)?$",d) and (d.split("__")[0]==app)==same]
                K[m,"listing tool of the same app run before" if f(ran,True) else "in view, not run" if f(known,True) else "NOT in view, same-named tool of another app run" if f(ran,False) else "not in view",r["ok"]]+=1
        for q in st["res"]: known.update(q.get("shown") or [])
print("IDS"); [print("  ",k,v) for k,v in sorted(K.items())]
D=collections.Counter(); why=[]
for k,e in C.ev.items():
    r=C.S[k]
    if not W.down(r): continue
    f=e["failures"]; tx=" ".join(x["trace"].split("----------")[-1] for x in f); left=re.search(r"In left but not right:\s*\[(.*?)\]",tx,re.S); lf=set(re.findall(r"'([\w.]+)'",left[1])) if left else set()
    only=len(f)==1 and lf and lf<={"file_system.File","file_system.Directory","gmail.Attachment"} or len(f)==1 and "no model changes" in f[0]["requirement"]
    D[k[1],"solved" if e.get("success") else "ONLY the left-over file or folder is wrong" if only else "other faults too"]+=1
    for i,s in enumerate(r["steps"]):
        z=[a for _,n,a in s["calls"] if "download_" in n or "download_attachment" in a]
        if z and len(why)<14: why.append((k[1],k[2],(s["why"] or s["text"])[-230:].replace("\n"," "))); break
print("DOWNLOADS",dict(D)); [print("  ",w) for w in why]
del_=sum(any("delete_file" in n for _,n,a,_,b in C.calls(r) if not b) for r in C.S.values() if W.down(r)); print("runs that deleted a file after downloading",del_)
