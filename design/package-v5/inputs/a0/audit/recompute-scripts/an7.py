import sys; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/recomp')
import load,json,collections,os
LED='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/ledger-scads-h.jsonl'
L=[json.loads(l) for l in open(LED) if l.strip()]
print(collections.Counter(x['kind'] for x in L))
done=[x for x in L if x['kind']=='done']; pend=[x for x in L if x['kind']=='pending']
print('done',len(done),'pending',len(pend))
ids=collections.Counter(x['id'] for x in done); print('dup done ids',[k for k,v in ids.items() if v>1][:5])
pre=collections.Counter(x['id'].rsplit('-',1)[0] for x in done)
tot=0
for t in sorted(os.listdir(load.R)):
    if t.startswith(('h0','h1','h2','hc')):
        n=len(load.rows(t)); tot+=n; print(t,n,'ledger',pre.get(t))
print('trace rows total',tot)
rid=set()
for t in os.listdir(load.R):
    if t.startswith(('h0','h1','h2','hc')):
        for x in load.rows(t): rid.add(x['id'])
print('ids in ledger not in traces',len([x for x in ids if x not in rid]),'ids in traces not in ledger',len([x for x in rid if x not in ids]))
print([x for x in ids if x not in rid][:10],[x for x in rid if x not in ids][:10])
pids=set(x['id'] for x in pend); print('pending without done',len(pids-set(ids)))
print('sum ledger spend',sum(x.get('spend') or 0 for x in done))
