import json,random,math,statistics as st
D=json.load(open('/home/omar/.claude/jobs/54b71024/tmp/r1-stats/data.json'))
def scen(t): return t.split('_')[0]
def quant(x,q):
    x=sorted(x); k=(len(x)-1)*q; f=int(k); c=min(f+1,len(x)-1); return x[f]+(x[c]-x[f])*(k-f)
def boot_ci(tasks, stat, B=4000, seed=0):
    """cluster (scenario) bootstrap percentile CI. tasks: list of per-task records; stat(list)->float"""
    rnd=random.Random(seed); cl={}
    for t in tasks: cl.setdefault(t['s'],[]).append(t)
    keys=list(cl); out=[]
    for _ in range(B):
        samp=[]
        for _ in keys: samp+=cl[rnd.choice(keys)]
        try: out.append(stat(samp))
        except ZeroDivisionError: pass
    return quant(out,.025),quant(out,.975)
def pairs(runC,runT):
    """runC/T: {task:(succ,cost,calls)} -> list of dict per task"""
    return [dict(t=t,s=scen(t),sc=runC[t][0],st=runT[t][0],cc=runC[t][1],ct=runT[t][1],nc=runC[t][2],nt=runT[t][2]) for t in runC if t in runT]
def avg_runs(listofpairs):
    """average several runs' pair lists per task (same tasks)"""
    out=[]
    for rows in zip(*listofpairs):
        r=dict(rows[0])
        for k in ['sc','st','cc','ct','nc','nt']: r[k]=sum(x[k] for x in rows)/len(rows)
        r['capped']=any(x['nc']>=48 or x['nt']>=48 for x in rows)
        out.append(r)
    return out
