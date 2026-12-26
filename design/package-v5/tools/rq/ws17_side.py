"""Phase 3.5: a failed run of version 3 beside one solved run of the same task (same model if possible): calls in short form, the last thought before the first change or the answer. Usage: ws17_side.py model:task ..."""
import json,sys,re,collections
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
want=[a.split(":") for a in sys.argv[1:]]; T={t for _,t in want}; R=collections.defaultdict(list)
for l in open(C.P+"rq/ws16/live/steps.jsonl"):
    r=json.loads(l)
    if r["t"] in T and r["dec"] is not None: R[r["t"]].append(r)
CH=re.compile(r"__(?!show|search|login|gather|call|get_)")
def pr(r,w):
    print(f"  [{w}] {r['m']} {r['arm']} steps {len(r['steps'])}"); n=0
    for i,s in enumerate(r["steps"]):
        L=[]
        for c,nm,a in s["calls"]:
            if nm=="tools__call":
                try: j=json.loads(a); nm=j["name"]; a=json.dumps(j.get("arguments"))
                except Exception: pass
            if nm.startswith("supervisor__show") or nm.endswith("__login"): continue
            q=next((q for q in s["res"] if q["id"]==c),{}); a=re.sub(r'"(access_token|file_system_access_token)": "[^"]*",? ?',"",a); L.append(f"{nm.split('__',1)[1]}{a[:150]}->{q.get('n')}")
        if not L: continue
        ch=any(CH.search(nm) for _,nm,_ in s["calls"]); n+=ch
        if ch and n==1 or any("complete_task" in x for x in L): print("     THINKS:",(s["why"] or s["text"])[-420:].replace("\n"," "))
        print("    ",i," ; ".join(L[:4])[:420],f"(+{len(L)-4})" if len(L)>4 else "")
        if n>=3 and not any("complete" in x for x in L) and i<len(r["steps"])-2: continue
for m,t in want:
    f=C.S[[k for k in C.S if k[1]==m and k[2]==t][0]]; print("=====",t,f["task"].split("# Real Task Instruction")[-1].split("Disclaimer")[0].strip()[:300]); e=C.ev[[k for k in C.ev if k[1]==m and k[2]==t][0]]; print("  WRONG:",[x["trace"].split("----------")[-1].strip()[:260].replace("\n"," ") for x in e["failures"]][:1])
    pr(f,"FAILED"); ok=sorted([r for r in R[t] if r["ok"]],key=lambda r:(r["m"]!=m,len(r["steps"])))
    if ok: pr(ok[0],"solved")
