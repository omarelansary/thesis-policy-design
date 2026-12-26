"""collect the full definition of every tool seen in the logs (lists and search results)"""
import glob,json,multiprocessing,os
L="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/"
def f(p):
    with open(p,"rb") as h:
        h.seek(0,2); n=h.tell(); b=min(n,1<<20)
        while True:
            h.seek(n-b); d=h.read().rstrip(b"\n"); i=d.rfind(b"\n")
            if i>=0 or b==n: break
            b=min(n,b*4)
    try: x=json.loads(d[i+1:])
    except ValueError: return {}
    D={z["function"]["name"]:z for z in x["input"].get("tools") or []}
    for q in x["input"]["messages"]:
        c=str(q.get("content")) if q.get("role")=="tool" else ""
        if c.startswith("[{") and '"function"' in c[:4000]:
            try:
                for z in json.loads(c): D[z["function"]["name"]]=z
            except Exception: pass
    return D
if __name__=="__main__":
    P=glob.glob(L+"runs-ws14/sc*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")+glob.glob(L+"runs-ws15/sc*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")
    A={}
    with multiprocessing.Pool(3) as p:
        for D in p.imap_unordered(f,P,16): A.update(D)
    json.dump(A,open("/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws16/live/defs.json","w")); print(len(A),"definitions")
