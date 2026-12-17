import json,re,random,collections,statistics as st,sys
B='/tmp/claude-1000/s/917952554576/scratchpad/mp/recur/'
sc=[]
for i in range(1,51):
    d=json.load(open(B+'vmb/qa_%d.json'%i))['related_to_vehicle_preference']
    qs=[]
    for it in d:
        tools=set()
        for c in it['new_answer']:
            m=re.match(r'\s*([A-Za-z0-9_]+)\s*\(',c)
            if m: tools.add(m.group(1))
        qs.append(tools)
    sc.append(qs)
print('scenarios',len(sc),'queries/scenario',collections.Counter(len(s) for s in sc))
allq=[(i,j,q) for i,s in enumerate(sc) for j,q in enumerate(s)]
print('queries',len(allq),'empty-tool queries',sum(1 for _,_,q in allq if not q))
cnt=collections.Counter(t for _,_,q in allq for t in q)
print('distinct tools used',len(cnt),'mean tools/query',round(st.mean(len(q) for _,_,q in allq),2))
def mod(t): return '_'.join(t.split('_')[:2])
print('distinct modules',len(set(mod(t) for t in cnt)))
print('top tools',cnt.most_common(6))
def cover(T,U): return len(T&U)/len(T) if T else None
random.seed(1)
def run(level):
    f=(lambda s:s) if level=='tool' else (lambda s:{mod(t) for t in s})
    own=[];rnd=[];pop=[]
    for i,s in enumerate(sc):
        for j,q in enumerate(s):
            T=f(q)
            if not T: continue
            U=set().union(*[f(x) for k,x in enumerate(s) if k!=j])
            own.append(cover(T,U))
            # random placebo: 9 queries drawn from other scenarios
            pool=[x for ii,ss in enumerate(sc) if ii!=i for x in ss]
            r=[]
            for _ in range(200):
                U2=set().union(*[f(x) for x in random.sample(pool,9)]); r.append(cover(T,U2))
            rnd.append(st.mean(r))
            # popularity placebo: size-matched top-N tools from other scenarios, N=|U|
            c2=collections.Counter(t for ii,ss in enumerate(sc) if ii!=i for x in ss for t in f(x))
            top=set(t for t,_ in c2.most_common(len(U)))
            pop.append(cover(T,top))
    return own,rnd,pop
for level in ('tool','module'):
    own,rnd,pop=run(level)
    print(level,'n',len(own),'| covered by 9 sibling queries of same scenario: %.3f'%st.mean(own),'| 9 random queries from other scenarios: %.3f'%st.mean(rnd),'| popularity set of same size: %.3f'%st.mean(pop))
# by number of earlier queries k (file order), tool level
for k in (1,3,5,9):
    v=[];vr=[]
    for i,s in enumerate(sc):
        for j,q in enumerate(s):
            if j<k or not q: continue
            U=set().union(*s[j-k:j]); v.append(cover(q,U))
            pool=[x for ii,ss in enumerate(sc) if ii!=i for x in ss]
            vr.append(st.mean(cover(q,set().union(*random.sample(pool,k))) for _ in range(100)))
    print('prefix k=%d n=%d own %.3f random %.3f'%(k,len(v),st.mean(v),st.mean(vr)))
# fraction of queries with ANY overlap with siblings
anyov=[bool(q & set().union(*[x for kk,x in enumerate(s) if kk!=j])) for s in sc for j,q in enumerate(s) if q]
print('queries with at least one tool seen in sibling queries: %.3f'%st.mean(anyov))
