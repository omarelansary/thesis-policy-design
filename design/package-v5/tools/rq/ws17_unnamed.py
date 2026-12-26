"""Phase 3.5 (AUTH-099), repair 12: which changing tools act on stored items that their arguments do not name, and which reading tool shows these items? Asked once per app, before any run, from names, descriptions and arguments only; no example from AppWorld in the question. Three models, temperature 0.
(A first, broader question with groups of 24 tools used up the output or met the request limit and gave no result; it is not used.)
Prediction written before: all three models pair amazon__place_order with amazon__show_cart; at most 25 tools per model get a pair."""
import json,sys,os,re,time,collections,concurrent.futures as cf,urllib.request
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_or as X
W="/home/omar/Documents/thesis-policy-design/.claude/worktrees/_work-tmp/unnamed/"; os.makedirs(W,exist_ok=True)
D=json.load(open(X.B+"rq/ws16/live/defs.json")); f=lambda z:(z.get("function") or z); READ=re.compile(r"__(show|search|get)_|_exists$"); SKIP=re.compile(r"__(login|logout|signup|verify|reset)")
app=lambda d:d.split("__")[0]; T=[d for d in D if app(d) not in("tools","supervisor") and not READ.search(d) and not SKIP.search(d)]
line=lambda d:f"{d} | {f(D[d])['description'][:220]} | arguments: {', '.join(a for a in f(D[d])['parameters']['properties'] if 'access_token' not in a)}"
Q="""You see the tools of one software system. The first list are tools that change something, the second list are tools that only read.
Some changing tools act on stored items that their arguments do not name. The caller then may not know which items the call includes. Find these tools, and for each the one reading tool that shows the items it would act on.
A tool whose arguments name the item it changes (for example by an id or a path) does not belong in the answer.
Answer with one line per tool found: changing_tool | reading_tool . Write NONE if there is none. Decide quickly, no explanation.
"""
def jobs():
    J=[]
    for a in sorted({app(d) for d in T}):
        c=[d for d in T if app(d)==a]; J+=[(a,i,c[i:i+14]) for i in range(0,len(c),14)]
    return J
def ask(m,a,i,c):
    p=f"{W}{m}-{a}-{i}.json"
    if os.path.exists(p): return json.load(open(p))
    r=[d for d in D if app(d)==a and READ.search(d)]
    b={"model":X.SC[m],"messages":[{"role":"user","content":Q+"\nCHANGING TOOLS\n"+"\n".join(map(line,c))+"\n\nREADING TOOLS\n"+"\n".join(map(line,r))}],"temperature":0,"seed":100,"max_tokens":12000}; e=""
    for w in(0,15,30,45):
        time.sleep(w)
        try: z=json.load(urllib.request.urlopen(urllib.request.Request("https://llm.scads.ai/v1/chat/completions",data=json.dumps(b).encode(),headers={"Authorization":"Bearer "+X.SK,"Content-Type":"application/json"}),timeout=200)); break
        except Exception as x: e=type(x).__name__+str(getattr(x,"code","")); z=None
    if not z: return [m,a,i,e,[]]
    k=z["choices"][0]; L=[[q.strip(" `*.") for q in l.split("|")] for l in (k["message"].get("content") or "").splitlines() if "|" in l]; o=[m,a,i,k.get("finish_reason"),[q[:2] for q in L if q[0] in c]]
    if o[3]=="stop": json.dump(o,open(p,"w"))
    return o
if __name__=="__main__":
    J=jobs(); M=[sys.argv[1]] if len(sys.argv)>1 else list(X.SC)
    with cf.ThreadPoolExecutor(3) as p: O=list(p.map(lambda j:ask(*j),[(m,*j) for j in J for m in M]))
    print("changing tools",len(T),"| requests",len(O),"| not finished:",[o[:4] for o in O if o[3]!="stop"])
    if len(M)==3:
        json.dump(O,open(X.B+"rq/ws17/live-unnamed.json","w"),indent=1); V=collections.defaultdict(dict)
        for m,_,_,_,L in O:
            for c,r in L: V[c][m]=r
        print({m:sum(m in v for v in V.values()) for m in M})
        for c,v in sorted(V.items(),key=lambda q:(-len(q[1]),q[0])): print("  ",len(v),c,v)
