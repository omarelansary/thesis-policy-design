import sys; sys.path.insert(0, "/tmp/claude-1000/s/917952554576/scratchpad/mp/m3")
from load import *
import itertools, statistics
T = load()
sc = collections.defaultdict(list)
for t, v in T.items(): sc[v["scen"]].append(t)
S = {s: frozenset().union(*[T[t]["need"] for t in ts]) for s, ts in sc.items()}
inter = {s: frozenset.intersection(*[T[t]["need"] for t in ts]) for s, ts in sc.items()}
print("scenario union size", sorted(collections.Counter(len(v) for v in S.values()).items()))
print("sibling intersection / union", statistics.mean(len(inter[s])/len(S[s]) for s in S))
# API frequency over scenarios
f = collections.Counter(a for v in S.values() for a in v)
print("apis in >=10 scenarios", sum(1 for a,c in f.items() if c>=10), "in 1 scenario", sum(1 for c in f.values() if c==1), "total", len(f))
print(f.most_common(12))
# pairwise scenario jaccard
J=[len(S[a]&S[b])/len(S[a]|S[b]) for a,b in itertools.combinations(S,2)]
print("mean pair jaccard", statistics.mean(J), "share pairs with zero overlap", sum(1 for x in J if x==0)/len(J))
# per-scenario: share of needed APIs that appear in any other scenario
print("share of scenario's apis seen in some other scenario", statistics.mean(len([a for a in S[s] if f[a]>1])/len(S[s]) for s in S))
# families by app signature
fam = collections.defaultdict(list)
for s in S: fam[frozenset(a.split(".")[0] for a in S[s])].append(s)
for a,v in fam.items(): print(sorted(a), len(v), "train" if all(T[sc[s][0]]['split']=='train' for s in v) else "mixed/dev")
print("scen split", collections.Counter(T[sc[s][0]]["split"] for s in S))
