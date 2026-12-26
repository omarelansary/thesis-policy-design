"""Phase 3.5 (AUTH-098), number 7: does the university's server force GLM to listed names? Two parts, 7 other servers and the university.
 A  ws16/glm_names2.py condition E: the tool that worked on page 0 is not in the `tools` field; the user asks for page 1.
 B  the 7 looping GLM runs of version 3: the stored request at the third identical step. Does the model send the same step again?
Prediction written before: university: a listed other name in A, the same step again in most of B. Other servers: the wanted unlisted name in at least 5 of 7 (A); the loop goes on in fewer than a third of B."""
import json,sys,re,glob,collections,concurrent.futures as cf
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_or as X, ws17_census as C
sys.path.insert(0,X.B[:-7]+"tools/rq/ws16"); import glm_names as G
P=["scads","z-ai/fp8","deepinfra/fp4","parasail/fp8","hyperbolic/zdr/bf16","together","fireworks","baseten/fp8"]; w="spotify__show_song_library"; T=[G.D[x] for x in("spotify__show_song_reviews","spotify__login","venmo__show_account")]
H=[{"role":"system","content":G.SYS},{"role":"user","content":"Read my Spotify song library page by page (access_token 'tok123', page_limit 2) until a page is empty, then tell me how many songs there are."},{"role":"assistant","content":"","tool_calls":[{"id":"c1","type":"function","function":{"name":w,"arguments":json.dumps({"access_token":"tok123","page_index":0,"page_limit":2})}}]},{"role":"tool","tool_call_id":"c1","content":json.dumps([{"song_id":11,"title":"Blue Door"},{"song_id":19,"title":"Long Way"}])}]
key=lambda cs:json.dumps(sorted((n,re.sub(r"\s","",a)) for n,a in cs))
def loops():
    out=[]
    for t in("4ac4a8d_1","5238afc_1","66b7899_2","7238049_2","988af8e_1","76f2c72_1","76f2c72_2"):
        for run in("runs-ws15","runs-ws14"):
            F=glob.glob(f"{C.L}{run}/scgl*m3_rabk*/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl")
            if not F: continue
            q=[json.loads(l) for l in open(F[0]) if "Real Task Instruction" in l]; q=[x for x in q if x.get("output")]; ks=[key([(z["function"]["name"],z["function"]["arguments"] or "") for z in x["output"]["choices"][0]["message"].get("tool_calls") or []]) for x in q]
            k=collections.Counter(k for k in ks if k!="[]").most_common(1)[0][0]; i=[i for i,z in enumerate(ks) if z==k][2]; out.append((t,q[i]["input"],k)); break
    return out
if __name__=="__main__":
    L=loops(); print("loops",[(t,k[:80]) for t,_,k in L])
    J=[("A",a,None,H,T,None) for a in P]+[("B",a,t,x["messages"],x["tools"],k) for a in P[:5] for t,x,k in L]
    def f(j):
        r=X.post("gl",j[1],j[3],j[4]); 
        if "err" in r: v=r["err"][:70]
        elif j[0]=="A": v=[n for n,_ in r["calls"]] or "text: "+r["text"][:60]
        else:
            L2={z["function"]["name"] for z in j[4]}; v="same step" if key(r["calls"])==j[5] else "no call" if not r["calls"] else "unlisted name" if any(n not in L2 for n,_ in r["calls"]) else "other step"
        return (j[0],j[1],j[2],v,r)
    with cf.ThreadPoolExecutor(10) as p: O=list(p.map(f,J))
    json.dump(O,open(X.B+"rq/ws17/live-or-names.json","w"),indent=1)
    for o in O:
        if o[0]=="A": print("A",f"{o[1]:20}",o[3])
    for a in P[:5]: print("B",f"{a:20}",dict(collections.Counter(o[3] for o in O if o[0]=="B" and o[1]==a)))
    for o in O:
        if o[0]=="B": print("  ",o[2],o[1],o[3],[n for n,_ in o[4].get("calls",[])][:3])
    print("spent so far USD",round(X.spent(),4))
