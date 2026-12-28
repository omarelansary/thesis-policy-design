#!/usr/bin/env python3
# practice tasks only (train/dev): search agent. needed(task) = tools used in at least half of the solved runs of that task by any agent; when a needed tool is never returned by a search, was it at least asked for?
import json,glob,os,collections,sys
R='/home/omar/Documents/thesis-policy-design/design/package-v5/'; sys.path.insert(0,R+'tools/rq'); import ws23_memory as Y, ws8_memory as M8
L=R+'inputs/pilot/local/'; prac={t for s in ('dev','train') for t in json.load(open(R+f'inputs/rq/ws8/plans/tasks-{s}-source.json'))['tasks']}; prac|={t[:-1]+v for t in prac for v in '123'}
ds=[d for r in ('runs-rq-train','runs-ws14','runs-ws23-trial','runs-ws24','runs-ws8') for d in glob.glob(L+r+'/sc*') if os.path.exists(d+'/evaluation.json') and os.path.exists(d+'/events.jsonl') and '-ca' not in d]
use,cnt=collections.defaultdict(collections.Counter),collections.Counter(); A=[]
for d in ds:
    E=json.load(open(d+'/evaluation.json'))['individual']; T=Y.tools(d); S=json.load(open(d+'/stats.json'))['tasks']
    for t,x in E.items():
        if t not in prac: continue
        if x['success']: cnt[t]+=1; use[t].update(set(T.get(t,[])))
    if '-a1-' in d and not os.path.exists(d+'/queries.jsonl'): print('no search log, skipped:',d.split('/')[-1])
    elif '-a1-' in d:
        Q={}
        for l in open(d+'/queries.jsonl'): r=json.loads(l); Q[r['task']]=r['searches']
        for t in E:
            if t in prac: A.append((d.split('/')[-1][2:4],t,E[t]['success'],Q.get(t,[]),T.get(t,[]),S[t].get('terminated')))
O=collections.defaultdict(collections.Counter)
for m,t,ok,q,used,end in A:
    c=O[m,'solved' if ok else 'failed']; c['runs']+=1; c['searches']+=len(q); c['step limit']+=end=='step_cap'
    if cnt[t]<2: c['no reference']+=1; continue
    need={n for n,k in use[t].items() if k>=.5*cnt[t]}; seen={n for s in q for n in s['returned']}|set(used); miss=need-seen
    if not miss: c['every needed tool was returned']+=1; continue
    w=lambda n:set(n.replace('__','_').split('_'))
    asked=[n for n in miss if any(n.split('__')[0] in s['query'].lower() and len(w(n.split('__')[1])&{y for z in s['query'].lower().replace('_',' ').split() for y in (z,z.rstrip('s'),z+'s')})>=1 for s in q)]
    c['needed tool missing, search asked for something like it']+=bool(asked); c['needed tool missing, never asked for']+=not asked
for k,c in sorted(O.items()): print(*k,dict(c))
print('--- would the missing tool have been in a longer result of the same searches? same ranker, by position')
sys.path.insert(0,R+'tools/fixed_surface'); import fixed_surface as fs
J=json.load(open(R+'inputs/rq/ws16/live/defs.json')); D={k:v for k,v in J.items() if '__' in k and not k.startswith(('tools__','supervisor__')) and not k.endswith('__login')}; bm=fs.BM25(list(D.values()))
nm=lambda x: x if isinstance(x,str) else (x[0] if isinstance(x[0],str) else x[1])
probe=bm.rank('spotify follow artist'); print('ranker output looks like',str(probe[:2])[:200])
names=list(D); cache={}
def order(q):
    if q not in cache:
        r=bm.rank(q); cache[q]=[(x if isinstance(x,str) else names[x] if isinstance(x,int) else (names[x[1]] if isinstance(x[1],int) else x[1] if isinstance(x[1],str) else x[0])) for x in r]
    return cache[q]
chk=[0,0]
for m,t,ok,q,used,end in A:
    for s in q[:1]:
        if len(s['returned'])==3: chk[0]+=1; chk[1]+=[n for n in order(s['query'])][:3]==s['returned']
print('self-check: first three as returned in the run',chk[1],'of',chk[0])
for m in ('ds','gl','gp'):
    c=collections.Counter(); tools=collections.Counter()
    for mm,t,ok,q,used,end in A:
        if mm!=m or ok or cnt[t]<2: continue
        need={n for n,k in use[t].items() if k>=.5*cnt[t]}; miss={n for n in need-({n for s in q for n in s['returned']}|set(used)) if n in D}
        if not miss: continue
        c['failed runs with a missing tool']+=1; best={n:min([order(s['query']).index(n)+1 if n in order(s['query']) else 999 for s in q] or [999]) for n in miss}
        for k in (5,10,20): c[f'all missing tools within first {k}']+=max(best.values())<=k; c[f'at least one within first {k}']+=min(best.values())<=k
        for n,b in best.items(): tools['not in first 20' if b>20 else 'place 11-20' if b>10 else 'place 6-10' if b>5 else 'place 4-5']+=1
    print(m,dict(c),'| missing tools by best place:',dict(tools))
