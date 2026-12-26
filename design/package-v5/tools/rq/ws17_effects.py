"""Phase 3.5 (AUTH-099), repair 12, offline: every download in the stored runs of version 3, with what the run did afterwards, solved and failed; and all tools whose description says that something is saved, placed or sent."""
import json,sys,re,collections
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
D=json.load(open(C.P+"rq/ws16/live/defs.json"))
def un(n,a):
    if n=="tools__call":
        y=re.search(r'"name":\s*"([^"]+)"',a); n=y[1] if y else n
    return n,a
if __name__=="__main__":
    T=collections.defaultdict(collections.Counter); ex=[]
    for (s,m,t),r in C.S.items():
        Q=[(i,*un(n,a),next((q["t"][:140] for q in st["res"] if q["id"]==c),"")) for i,st in enumerate(r["steps"]) for c,n,a in st["calls"]]
        d=[q for q in Q if "__download_" in q[1] and "xecution failed" not in q[3]]
        if not d: continue
        i=d[0][0]; aft=[q for q in Q if q[0]>=i]; rm=any(re.search(r"file_system__delete_(file|directory)",q[1]) for q in aft); use="attached" if any(re.search("attach",q[1]) for q in aft) else "moved or copied" if any(re.search("file_system__(move|copy|compress)",q[1]) for q in aft) else "read" if any("show_file" in q[1] for q in aft) else "nothing seen"
        ok=r["ok"]; T[m,d[0][1],use,"deleted after" if rm else "left"][ok]+=1; ex.append((m,t,ok,d[0][1],use,rm))
    print("model, first download, then used for, file | solved, failed")
    for k,c in sorted(T.items()): print("  ",*k,"|",c[True],c[False])
    json.dump(ex,open(C.P+"rq/ws17/live-downloads.json","w"))
    print("download tools:",[d for d in D if "__download_" in d]); f=lambda z:(z.get("function") or z)
    for d in [d for d in D if "__download_" in d][:3]+["amazon__place_order","amazon__add_product_to_cart"]: print("  ",d,"|",f(D[d])["description"][:260],"|",{k:v.get("description","")[:110] for k,v in f(D[d])["parameters"]["properties"].items() if k not in("access_token",)})
    pre=collections.Counter(re.sub(r"_.*","",d.split("__")[1]) for d in D); print(len(D),"tools; first words:",pre.most_common(60))
