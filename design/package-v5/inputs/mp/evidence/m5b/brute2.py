import sys; sys.dont_write_bytecode = True
import importlib.util, random, math, re, json
from collections import Counter
sys.argv = ["x"]
spec = importlib.util.spec_from_file_location("brute", "/tmp/claude-1000/s/917952554576/scratchpad/mp/m5b/brute.py"); br = importlib.util.module_from_spec(spec); spec.loader.exec_module(br)
spec = importlib.util.spec_from_file_location("sim_b", "/tmp/claude-1000/s/917952554576/scratchpad/mp/m3b/sim_b.py"); sb = importlib.util.module_from_spec(spec); spec.loader.exec_module(sb)
STOP = set("the a an of to and in on my i me for with that is are it from all at by or as be this your you their its".split())
instr = {}
for split in ("train","dev"):
    for t in open(br.ROOT+f"datasets/{split}.txt").read().split():
        instr[t] = [w for w in re.findall(r"[a-z]+", json.load(open(br.ROOT+f"tasks/{t}/specs.json"))["instruction"].lower()) if w not in STOP]
def cos_k(users, k, a, b):   # df from ALL sessions with index < k, recomputed from scratch
    docs = [u[i] for u in users for i in range(k)]; N = len(docs); df = Counter()
    for t in docs:
        for w in set(instr[t]): df[w] += 1
    def vec(t):
        c = Counter(instr[t]); v = {w: (1+math.log(n))*(math.log((N+1)/(df[w]+1))+1) for w,n in c.items()}; nr = math.sqrt(sum(x*x for x in v.values())) or 1
        return {w: x/nr for w,x in v.items()}
    va, vb = vec(a), vec(b); return sum(x*vb.get(w,0) for w,x in va.items())
rng = random.Random(1*1000003+17); draws=[[sb.SCHEMES["B2"](rng, 8, beta=4.0) for _ in range(60)] for _ in range(2)]
tot = Counter()
for users in draws:
    for ui,u in enumerate(users):
        for k in range(1,8):
            tgt=u[k]; need=br.NEED[tgt]; store=u[:k]
            cnt=Counter(); last={}
            for i,t in enumerate(store):
                for a in br.NEED[t]: cnt[a]+=1; last[a]=i
            g=[a for a in sorted(cnt,key=lambda a:(-cnt[a],-last[a],a)) if cnt[a]/k>=0.7 and cnt[a]>=2][:3]
            pl=br.p2(users,ui,k,br.SCEN_OF[tgt],5)[:len(g)]
            tot["gate_n"]+=len(g); tot["gate_h"]+=len(set(g)&need); tot["gate_s"]+=bool(g); tot["p2m_h"]+=len(set(pl)&need); tot["sess"]+=1
            sc=Counter()
            if ui<12:
                cs=cos_k(users,k,tgt,tgt) # unused
                for t in store:
                    s=cos_k(users,k,tgt,t)
                    if s>=0.2:
                        for a in br.NEED[t]: sc[a]+=s
                ot=[a for a,_ in sorted(sc.items(),key=lambda x:(-x[1],x[0]))[:3]]
                pt=br.p2(users,ui,k,br.SCEN_OF[tgt],5)[:len(ot)]
                tot["t_sess"]+=1; tot["t_n"]+=len(ot); tot["t_h"]+=len(set(ot)&need); tot["t_p2h"]+=len(set(pt)&need)
print({k:v for k,v in tot.items()})
print("gate70c2 h", tot["gate_h"]/tot["gate_n"], "P2@ h", tot["p2m_h"]/tot["gate_n"], "seeded share", tot["gate_s"]/tot["sess"])
print("task h(12 users)", tot["t_h"]/tot["t_n"], "P2@", tot["t_p2h"]/tot["t_n"], "s", tot["t_n"]/3/tot["t_sess"] if False else None)
# same draws through sim_b
prng=random.Random(5); ACC,REC,_=sb.run_users(draws,8,prng)
for key in (("own_gate70c2",3),("P2@own_gate70c2",3)): a=ACC[key]; print(key, a["hits"]/a["offered"], a["seeded"]/a["sess"])
