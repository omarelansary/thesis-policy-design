import json,collections,statistics as st,random
B='/tmp/claude-1000/s/917952554576/scratchpad/mp/recur/'
d=json.load(open(B+'mp/en_release_data.json'))
print('tasks',len(d),'query types',len(set(t['query_type'] for t in d)))
tools=[set(t['chains']) for t in d]
print('tasks with empty chain',sum(1 for x in tools if not x),'mean distinct tools/task',round(st.mean(len(x) for x in tools),2))
cnt=collections.Counter(x for s in tools for x in s)
print('distinct tools in chains',len(cnt),'tools used by >=2 tasks',sum(1 for v in cnt.values() if v>=2))
# entity ids per task
ent=[]
for t in d:
    s=set()
    sc=t.get('sampled_contexts') or {}
    for srv,lst in sc.items():
        if isinstance(lst,list):
            for e in lst:
                if isinstance(e,dict) and 'id' in e: s.add((srv,str(e['id'])))
    ent.append(s)
ec=collections.Counter(e for s in ent for e in s)
print('tasks with any sampled entity',sum(1 for s in ent if s),'distinct entities',len(ec),'entities in >=2 tasks',sum(1 for v in ec.values() if v>=2),'max tasks per entity',max(ec.values()))
# are ids shared across servers (a person)? ids by value
vc=collections.Counter(i for s in ent for (_,i) in s)
# tool-overlap for pairs sharing an entity vs not
def cover(T,U): return len(T&U)/len(T) if T else 0
share=[];non=[]
idx=range(len(d))
for i in idx:
    for j in idx:
        if i<j:
            j_sh=bool(ent[i]&ent[j]); ov=len(tools[i]&tools[j])/max(1,len(tools[i]|tools[j]))
            (share if j_sh else non).append(ov)
print('pairs sharing an entity',len(share),'mean Jaccard of tools %.3f'%(st.mean(share) if share else float('nan')),'| pairs not sharing',len(non),'mean Jaccard %.3f'%st.mean(non))
# same server family (chains prefix)
srv=[set(x.split(':')[0] for x in s) for s in tools]
same=[];diff=[]
for i in idx:
    for j in idx:
        if i<j:
            ov=len(tools[i]&tools[j])/max(1,len(tools[i]|tools[j]))
            (same if srv[i]&srv[j] else diff).append(ov)
print('pairs sharing a server',len(same),'Jaccard %.3f'%st.mean(same),'| not sharing',len(diff),'Jaccard %.3f'%st.mean(diff))
# leave-one-out: share of a task's tools used by any of 9 random other tasks / by popularity / by 9 same-entity tasks
random.seed(1)
rnd=[];pop=[]
for i in idx:
    T=tools[i]
    if not T: continue
    others=[j for j in idx if j!=i]
    rnd.append(st.mean(cover(T,set().union(*[tools[j] for j in random.sample(others,9)])) for _ in range(200)))
    c2=collections.Counter(x for j in others for x in tools[j])
    top=set(x for x,_ in c2.most_common(20))
    pop.append(cover(T,top))
print('LOO: 9 random other tasks cover %.3f of a task\'s tools; top-20 popular tools cover %.3f'%(st.mean(rnd),st.mean(pop)))
# users: tasks per entity of the first server
print('top entity task-counts',ec.most_common(5))
