import sys; sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35")
from C_view2 import *
def task_text(r):
    p=glob.glob(L_+r["folder"]+"/experiments/outputs/*/tasks/%s/logs/lm_calls.jsonl"%r["task"])[0]
    for l in open(p):
        j=json.loads(l)
        us=[m["content"] for m in j["input"]["messages"] if m["role"]=="user"]
        for u in reversed(us):
            if "Disclaimer: This is a real task" in u or "real task" in u: return re.sub(r"\s+"," ",u.split("Disclaimer")[0])[-300:]
        return re.sub(r"\s+"," ",us[-1])[-300:]
def show3(r,cw=100,rw=100,maxi=12):
    print("--- %s %s solved=%d bill=%.1f req=%d err=%s"%(r["agent"],r["task"],r["solved"],r["bill"],r["requests"],r["counts"].get("errors")))
    head(r)
    for n,t in inter(r)[:maxi]:
        if int(n)<=3 and False: continue
        m=re.search(r"```python\n(.*?)```",t,re.S)
        code=m.group(1) if m else t[:cw]
        code=re.sub(r"try:\n\s*(.*?)\nexcept Exception.*","\\1",code,flags=re.S)
        res=re.sub(r"\s+"," ",t[m.end():] if m else "").replace("```","")
        bad=("Execution failed" in res) or ("Error" in res[:80])
        print("[%s] %s%s"%(n,clean(re.sub(r"\s+"," ",code))[:cw]," !! "+clean(res)[:rw+60] if bad else ""))
if __name__=="__main__":
    k=sys.argv[1]; items=sys.argv[2:]
    a,b=P[k]
    for it in items:
        m,task=it.split(":"); print("#####",k,m,task,"|",task_text(a[(m,task)][0]))
        print("failed v5p:",[x[:130] for x in a[(m,task)][0]["failed checks"][:2]],"| failed v6:",[x[:130] for x in b[(m,task)][0]["failed checks"][:2]])
        show3(a[(m,task)][0]); show3(b[(m,task)][0])
