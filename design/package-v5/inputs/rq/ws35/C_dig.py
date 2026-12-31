import sys; sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35")
from C_view3 import *
def exc_lines(t):
    out=[]
    for m in re.finditer(r"(Exception: [^\n]{0,140}|Syntax error[^\n]{0,100}|Usage of the following module[^\n]{0,60}|\w*Error: [^\n]{0,120})",t): out.append(m.group(1))
    return out
def dig(r):
    print("--- %s %s solved=%d bill=%.1f req=%d err=%s calls=%s prog=%s search=%s"%(r["agent"],r["task"],r["solved"],r["bill"],r["requests"],r["counts"].get("errors"),r["counts"].get("calls"),r["counts"].get("programs"),r["counts"].get("searches")))
    head(r)
    its=inter(r); ex=[]
    for n,t in its:
        for e in exc_lines(t): ex.append("[%s] %s"%(n,e.replace("\n"," ")))
    print("  exceptions:",len(ex),ex[:5])
    n,t=its[-2] if len(its)>1 else its[-1]
    m=re.search(r"```python\n(.*?)```",its[-1][1],re.S); print("  last:",re.sub(r"\s+"," ",clean(m.group(1)))[:160] if m else "")
if __name__=="__main__":
    k=sys.argv[1]; a,b=P[k]
    for it in sys.argv[2:]:
        m,task=it.split(":"); print("#####",k,m,task,"|",task_text(a[(m,task)][0])[:260])
        print("failed v5p:",[x[:140] for x in a[(m,task)][0]["failed checks"][:2]],"| failed v6:",[x[:140] for x in b[(m,task)][0]["failed checks"][:2]])
        dig(a[(m,task)][0]); dig(b[(m,task)][0])
