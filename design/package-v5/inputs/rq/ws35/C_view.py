import sys; sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35")
from C_ev import *
import re,glob
def inter(r):
    p=glob.glob(L_+r["folder"]+"/experiments/outputs/*/tasks/%s/logs/environment_io.md"%r["task"])[0]
    t=open(p).read()
    parts=re.split(r"### Environment Interaction (\d+)\n-+\n",t)
    return [(parts[i],parts[i+1]) for i in range(1,len(parts)-1,2)]
def instr(r):
    p=glob.glob(L_+r["folder"]+"/experiments/outputs/*/tasks/%s/logs/lm_calls.jsonl"%r["task"])[0]
    for l in open(p):
        j=json.loads(l); 
        for m in j["input"]["messages"]:
            if m["role"]=="user":
                c=m["content"]; i=c.find("My task is")
                if i<0: i=c.rfind("Task:")
                return c[i:i+500] if i>=0 else c[-400:]
        break
def show(r,cw=260,rw=200,maxi=40):
    print("=== %s %s %s solved=%d bill=%.1f req=%d"%(r["agent"],r["model"],r["task"],r["solved"],r["bill"],r["requests"]))
    for n,t in inter(r)[:maxi]:
        m=re.search(r"```python\n(.*?)```",t,re.S)
        code=m.group(1) if m else t[:cw]
        code=re.sub(r"try:\n\s*(.*?)\nexcept Exception.*","\\1",code,flags=re.S)
        res=t[m.end():] if m else ""
        res=re.sub(r"\s+"," ",res)
        print("[%s] %s\n    -> %s"%(n,re.sub(r"\s+"," ",code)[:cw],res[:rw]))
if __name__=="__main__":
    k,m,task=sys.argv[1:4]; a,b=P[k]; cw=int(sys.argv[4]) if len(sys.argv)>4 else 260; rw=int(sys.argv[5]) if len(sys.argv)>5 else 200
    r=a[(m,task)][0]; print(instr(r)); print("failed:",[(x if k=="x" else x)[:200] for x in a[(m,task)][0]["failed checks"]]); print("v6 failed:",b[(m,task)][0]["failed checks"][:2])
    show(a[(m,task)][0],cw,rw); show(b[(m,task)][0],cw,rw)
