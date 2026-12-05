import duckdb, collections, statistics
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/swechat"
con=duckdb.connect()
con.execute("SET memory_limit='5GB'; SET threads=4;")
con.execute(f"SET temp_directory='{D}/.duckdb_tmp'; SET max_temp_directory_size='15GB';")
# all Claude Code sessions with a known user, their time, API-call count
ses=con.execute(f"select session_id, user_id, epoch(created_at::TIMESTAMPTZ) t, api_call_count from '{D}/sessions.parquet' where agent='Claude Code' and user_id is not null and api_call_count is not null").fetchall()
need=collections.defaultdict(set)
for sid,q in con.execute(f"select session_id, regexp_extract(tool_input_json,'select:([^\"]+)',1) from '{D}/conversations.parquet' where turn_type='tool_use' and tool_name='ToolSearch' and tool_input_json like '%select:%'").fetchall():
    for n in q.split(','):
        n=n.strip()
        if n: need[sid].add(n)
for sid,n in con.execute(f"select session_id, tool_name from '{D}/conv_slim.parquet' where turn_type='tool_use' and is_mcp group by 1,2").fetchall(): need[sid].add(n)
byuser=collections.defaultdict(list)
for sid,u,t,a in ses:
    if t is not None: byuser[u].append((t,sid,a))
def bucket(a): return 3 if a<=5 else 10 if a<=15 else 30 if a<=60 else 100
HSTAR={ # from calc/memory_seed.py: r=0.1, K=1 and K=3, client discovery
 (1,3):.21,(1,10):.29,(1,30):.50,(1,100):.94,(3,3):.15,(3,10):.20,(3,30):.30,(3,100):.46}
def run(m,label,filt):
    res=collections.defaultdict(list); nses=0; nh=0
    for u,L in byuser.items():
        L.sort(); hist=collections.Counter(); started=False
        for t,sid,a in L:
            g={n for n in need.get(sid,set()) if filt(n)}
            if started:
                seeds=[n for n,_ in hist.most_common(m)]
                used=sum(n in g for n in seeds)
                res[bucket(a)].append(used/m); nses+=1
            for n in g: hist[n]+=1
            if hist: started=True
    print(f"\n[{label}; own top-{m}; all later sessions of users after their first non-core need] sessions {nses}")
    tot=[x for v in res.values() for x in v]
    print(f"  overall seed precision h = {statistics.mean(tot):.3f}")
    for T in (3,10,30,100):
        v=res.get(T,[])
        if v: print(f"  length class T~{T}: sessions {len(v)}, h {statistics.mean(v):.3f}; break-even h* (r=0.1, client) K=1 {HSTAR[(1,T)]:.2f}, K=3 {HSTAR[(3,T)]:.2f}")
for m in (3,):
    run(m,"all non-core (loads + MCP calls)",lambda n:True)
    run(m,"MCP only",lambda n:n.startswith('mcp__'))
