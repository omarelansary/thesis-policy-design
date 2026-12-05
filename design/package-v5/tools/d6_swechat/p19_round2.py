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

def run(tau,label,filt,m=3):
    hit=0; off=0; ses_off=0; nses=0; need_total=0; covered=0
    byT=collections.defaultdict(lambda:[0,0,0])
    for u,L in byuser.items():
        L.sort(); cnt=collections.Counter(); nprev=0; started=False
        for t,sid,a in L:
            g={n for n in need.get(sid,set()) if filt(n)}
            if started:
                cand=[n for n,c in cnt.most_common(m) if c/nprev>=tau]
                nses+=1; need_total+=len(g); covered+=sum(n in g for n in cand)
                if cand:
                    ses_off+=1; off+=len(cand); u_=sum(n in g for n in cand); hit+=u_
                    b=byT[bucket(a)]; b[0]+=u_; b[1]+=len(cand); b[2]+=1
            nprev+=1
            for n in g: cnt[n]+=1
            if cnt: started=True
    print(f"\n[{label}; seeds only for names used in at least {int(tau*100)}% of the user's earlier sessions, up to {m}] later sessions {nses}; sessions with any seed {ses_off} ({ses_off/nses:.3f}); seeds offered {off}; precision h {hit/off if off else 0:.3f}; share of all needed names covered {covered/need_total if need_total else 0:.3f}")
    for T in (3,10,30,100):
        b=byT.get(T)
        if b and b[1]: print(f"   T~{T}: sessions with seeds {b[2]}, h {b[0]/b[1]:.3f}  (h* K=1 {HSTAR[(1,T)]:.2f}, K=3 {HSTAR[(3,T)]:.2f})")
for tau in (0.2,0.35,0.5,0.7):
    run(tau,"all non-core",lambda n:True)
run(0.35,"MCP only",lambda n:n.startswith('mcp__'))
run(0.5,"MCP only",lambda n:n.startswith('mcp__'))
