import sys; sys.dont_write_bytecode=True
import importlib.util, random, math, re, json
from collections import Counter
sys.argv=["x"]
def L(n,p):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
br=L("brute","/tmp/claude-1000/s/917952554576/scratchpad/mp/m5b/brute.py"); sb=L("sim_b","/tmp/claude-1000/s/917952554576/scratchpad/mp/m3b/sim_b.py")
STOP=set("the a an of to and in on my i me for with that is are it from all at by or as be this your you their its".split())
instr={}
for split in ("train","dev"):
    for t in open(br.ROOT+f"datasets/{split}.txt").read().split():
        instr[t]=[w for w in re.findall(r"[a-z]+",json.load(open(br.ROOT+f"tasks/{t}/specs.json"))["instruction"].lower()) if w not in STOP]
rng=random.Random(1*1000003+17); draws=[[sb.SCHEMES["B2"](rng,8,beta=4.0) for _ in range(60)] for _ in range(3)]
tot=Counter()
for users in draws:
    for k in range(1,8):
        docs=[u[i] for u in users for i in range(k)]; N=len(docs); df=Counter()
        for t in docs:
            for w in set(instr[t]): df[w]+=1
        cache={}
        def vec(t):
            if t not in cache:
                c=Counter(instr[t]); v={w:(1+math.log(n))*(math.log((N+1)/(df[w]+1))+1) for w,n in c.items()}; nr=math.sqrt(sum(x*x for x in v.values())) or 1; cache[t]={w:x/nr for w,x in v.items()}
            return cache[t]
        cos=lambda a,b: sum(x*vec(b).get(w,0) for w,x in vec(a).items())
        for ui,u in enumerate(users):
            tgt=u[k]; need=br.NEED[tgt]; sc=Counter()
            for t in u[:k]:
                s=cos(tgt,t)
                if s>=0.2:
                    for a in br.NEED[t]: sc[a]+=s
            ot=[a for a,_ in sorted(sc.items(),key=lambda x:(-x[1],x[0]))[:3]]
            pt=br.p2(users,ui,k,br.SCEN_OF[tgt],5)[:len(ot)]
            tot["s"]+=bool(ot); tot["sess"]+=1; tot["n"]+=len(ot); tot["h"]+=len(set(ot)&need); tot["ph"]+=len(set(pt)&need)
print("MINE task h",tot["h"]/tot["n"],"P2@",tot["ph"]/tot["n"],"s",tot["s"]/tot["sess"])
ACC,REC,_=sb.run_users(draws,8,random.Random(5))
for key in (("own_task",3),("P2@own_task",3)): a=ACC[key]; print("THEIRS",key,a["hits"]/a["offered"],a["seeded"]/a["sess"])
