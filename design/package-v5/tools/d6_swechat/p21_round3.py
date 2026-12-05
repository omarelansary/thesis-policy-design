import duckdb, collections, math, re, statistics
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/swechat"
con=duckdb.connect()
con.execute("SET memory_limit='5GB'; SET threads=4;")
con.execute(f"SET temp_directory='{D}/.duckdb_tmp'; SET max_temp_directory_size='15GB';")
ses=con.execute(f"select session_id, user_id, epoch(created_at::TIMESTAMPTZ) t, api_call_count from '{D}/sessions.parquet' where agent='Claude Code' and user_id is not null and api_call_count is not null and created_at is not null").fetchall()
need=collections.defaultdict(set)
for sid,q in con.execute(f"select session_id, regexp_extract(tool_input_json,'select:([^\"]+)',1) from '{D}/conversations.parquet' where turn_type='tool_use' and tool_name='ToolSearch' and tool_input_json like '%select:%'").fetchall():
    for n in q.split(','):
        n=n.strip()
        if n: need[sid].add(n)
for sid,n in con.execute(f"select session_id, tool_name from '{D}/conv_slim.parquet' where turn_type='tool_use' and is_mcp group by 1,2").fetchall(): need[sid].add(n)
first={}
for sid,txt in con.execute(f"select session_id, substr(content,1,3000) from '{D}/conversations.parquet' where turn_type='user_prompt' and is_first_turn").fetchall(): first[sid]=txt or ''
tok=lambda s:[w for w in re.findall(r"[a-z][a-z0-9_]{2,}",s.lower())]
docs={sid:collections.Counter(tok(first.get(sid,''))) for sid,_,_,_ in ses}
df=collections.Counter()
for c in docs.values():
    for w in c: df[w]+=1
N=len(docs)
idf={w:math.log((N+1)/(d+1))+1 for w,d in df.items()}
vec={}
for sid,c in docs.items():
    v={w:(1+math.log(n))*idf[w] for w,n in c.items()}
    nm=math.sqrt(sum(x*x for x in v.values())) or 1.0
    top=sorted(v.items(),key=lambda kv:-kv[1])[:30]
    nm=math.sqrt(sum(x*x for _,x in top)) or 1.0
    vec[sid]={w:x/nm for w,x in top}
def sim(a,b):
    if len(a)>len(b): a,b=b,a
    return sum(x*b.get(w,0) for w,x in a.items())
def bucket(a): return 3 if a<=5 else 10 if a<=15 else 30 if a<=60 else 100
HSTAR={(1,3):.21,(1,10):.29,(1,30):.50,(1,100):.94,(3,3):.15,(3,10):.20,(3,30):.30,(3,100):.46}
byuser=collections.defaultdict(list)
for sid,u,t,a in ses: byuser[u].append((t,sid,a))
allsess=sorted((t,sid,u,a) for sid,u,t,a in ses)
def evaluate(policy,label,m=3):
    hit=off=nses=sess_off=0; byT=collections.defaultdict(lambda:[0,0]); cov=need_tot=0
    hist_user=collections.defaultdict(list)   # user -> list of (sid)
    started=set(); pool=[]
    for t,sid,u,a in allsess:
        g=need.get(sid,set())
        if u in started:
            nses+=1; need_tot+=len(g)
            seeds=policy(sid,u,hist_user[u],pool)
            if seeds:
                sess_off+=1; off+=len(seeds); h=sum(n in g for n in seeds); hit+=h; byT[bucket(a)][0]+=h; byT[bucket(a)][1]+=len(seeds); cov+=h
        hist_user[u].append(sid); pool.append((sid,u))
        if g or u in started: started.add(u)
    print(f"\n[{label}] later sessions {nses}; with seeds {sess_off} ({sess_off/nses:.3f}); precision h {hit/off if off else 0:.3f}; share of needed names covered {cov/need_tot if need_tot else 0:.3f}")
    for T in (3,10,30,100):
        b=byT.get(T)
        if b and b[1]: print(f"   T~{T}: h {b[0]/b[1]:.3f} (seeds {b[1]}; h* K=1 {HSTAR[(1,T)]:.2f}, K=3 {HSTAR[(3,T)]:.2f})")
def seeds_from(neigh,m,minsim):
    c=collections.Counter()
    for s_,sm in neigh:
        if sm>=minsim:
            for n in need.get(s_,()): c[n]+=sm
    return [n for n,_ in c.most_common(m)]
def freq_user(sid,u,H,pool,m=3):
    c=collections.Counter(n for s_ in H for n in need.get(s_,()))
    return [n for n,_ in c.most_common(m)]
def knn_user(minsim,k=3):
    def f(sid,u,H,pool):
        if not H: return []
        v=vec[sid]
        nb=sorted(((s_,sim(v,vec[s_])) for s_ in H),key=lambda x:-x[1])[:k]
        return seeds_from(nb,3,minsim)
    return f
def knn_pool(minsim,k=5):
    cache={}
    def f(sid,u,H,pool):
        v=vec[sid]
        nb=sorted(((s_,sim(v,vec[s_])) for s_,uu in pool[-600:] if uu!=u),key=lambda x:-x[1])[:k]
        return seeds_from(nb,3,minsim)
    return f
evaluate(freq_user,"own frequency top-3 (baseline, as before)")
for ms in (0.0,0.3,0.5):
    evaluate(knn_user(ms),f"own kNN on the first prompt, nearest 3 own sessions, similarity >= {ms}")
evaluate(knn_pool(0.3),"pooled kNN (other users' sessions) on the first prompt, similarity >= 0.3")
