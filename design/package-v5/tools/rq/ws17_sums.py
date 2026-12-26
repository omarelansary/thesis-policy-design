"""Phase 3.5 (AUTH-097), number 8: adding up in the head. The same real rows (stored Venmo transactions of practice runs), cut to 5, 10, 20, 40 rows; question: the sum of the amounts, and how many are above 30. 4 lists x 4 lengths x 3 models = 48 requests, no tools, temperature 0.
Prediction written before: gpt-oss right at 5 and 10, worse at 40; DeepSeek and GLM right throughout."""
import json,os,re,glob,urllib.request,concurrent.futures as cf,sys
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_open as O, ws17_census as C
KEY=open(os.path.expanduser("~/.e-probe/scads.key")).read().strip(); M={"ds":"deepseek-ai/DeepSeek-V4.1-Flash","gl":"zai-org/GLM-5.3-Flash","gp":"openai/gpt-oss-120b"}
def rows():
    out=[]; seen=set()
    for f in sorted(glob.glob(f"{C.L}runs-ws14/scds*m3_rabk*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")):
        k=f.split("/tasks/")[1].split("_")[0]
        if k in seen: continue
        r={}
        for n,a,l in O.lists(f):
            if n in("venmo__show_transactions","venmo__show_social_feed"): r.update({x["transaction_id"]:x for x in l if "amount" in x})
        if len(r)>=40: seen.add(k); out.append(list(r.values())[:40])
        if len(out)==4: break
    return out
def ask(j):
    m,i,n,R=j; b={"model":M[m],"messages":[{"role":"user","content":json.dumps(R,indent=1)+"\n\nWhat is the sum of all amounts, and how many of the amounts are above 30? End with one line: SUM=<number> COUNT=<number>"}],"temperature":0,"seed":100,"max_tokens":8000}
    try: r=json.load(urllib.request.urlopen(urllib.request.Request("https://llm.scads.ai/v1/chat/completions",data=json.dumps(b).encode(),headers={"Authorization":"Bearer "+KEY,"Content-Type":"application/json"}),timeout=100))
    except Exception as e: return m,i,n,None,None,type(e).__name__,0
    t=re.sub(r"[*,$]","",r["choices"][0]["message"].get("content") or ""); s=re.findall(r"SUM\s*=\s*([\d.]+)",t); c=re.findall(r"COUNT\s*=\s*(\d+)",t); S=sum(x["amount"] for x in R); K=sum(x["amount"]>30 for x in R)
    return m,i,n,bool(s) and abs(float(s[-1].rstrip("."))-S)<.01,bool(c) and int(c[-1])==K,(s[-1:],round(S,2),c[-1:],K),r["usage"]["completion_tokens"]
if __name__=="__main__":
    L=rows(); print("lists",len(L)); J=[(m,i,n,l[:n]) for m in M for i,l in enumerate(L) for n in(5,10,20,40)]
    with cf.ThreadPoolExecutor(8) as p: R=list(p.map(ask,J))
    json.dump(R,open(C.P+"rq/ws17/live-sums.json","w"),indent=1)
    for m in M:
        for n in(5,10,20,40): z=[r for r in R if r[0]==m and r[2]==n and r[3] is not None]; print(m,n,"rows: sum right",sum(r[3] for r in z),"count right",sum(r[4] for r in z),"of",len(z),"output tokens",round(sum(r[6] for r in z)/max(1,len(z))),[r[5] for r in z if not(r[3] and r[4])])
