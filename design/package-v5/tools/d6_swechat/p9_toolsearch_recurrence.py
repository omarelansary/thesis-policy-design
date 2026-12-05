import duckdb, collections, statistics
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/swechat"
con=duckdb.connect()
con.execute("SET memory_limit='5GB'; SET threads=4;")
con.execute(f"SET temp_directory='{D}/.duckdb_tmp'; SET max_temp_directory_size='15GB';")
rows=con.execute(f"""
 select s.user_id, r.session_id, epoch(s.created_at::TIMESTAMPTZ) t, regexp_extract(r.tool_input_json,'select:([^"]+)',1) q
 from '{D}/conversations.parquet' r join '{D}/sessions.parquet' s using(session_id)
 where r.turn_type='tool_use' and r.tool_name='ToolSearch' and r.tool_input_json like '%select:%' and s.user_id is not null and s.agent='Claude Code'
""").fetchall()
# (user, session) -> set of selected names
sel=collections.defaultdict(set); T={}
for u,sid,t,q in rows:
    for n in q.split(','):
        n=n.strip()
        if n: sel[(u,sid)].add(n)
    T[(u,sid)]=t
print("ToolSearch select events: sessions", len(sel), "users", len({k[0] for k in sel}), "distinct names", len({n for v in sel.values() for n in v}))
def ismcp(n): return n.startswith("mcp__")
sizes=[len(v) for v in sel.values()]
print("distinct selected names per session: median", statistics.median(sizes), "p90", sorted(sizes)[int(0.9*len(sizes))], "share with >3:", round(sum(x>3 for x in sizes)/len(sizes),3))
print("share of selected-name instances that are MCP:", round(sum(ismcp(n) for v in sel.values() for n in v)/sum(sizes),3))
order=sorted(sel, key=lambda k:T[k])
def run(filt, label):
    own=collections.defaultdict(collections.Counter); glob=collections.Counter(); ownseen=collections.defaultdict(set); gseen=set()
    res=collections.defaultdict(list); nsess=0; users_later=set()
    # users with >=2 qualifying sessions
    cnt=collections.Counter(k[0] for k in order if any(filt(n) for n in sel[k]))
    for k in order:
        u=k[0]; g=[n for n in sel[k] if filt(n)]
        if not g: continue
        if cnt[u]>=2 and ownseen[u]:   # a later session for a user with history
            nsess+=1; users_later.add(u)
            res['own_any_seen'].append(sum(n in ownseen[u] for n in g)/len(g))
            res['anyone_seen'].append(sum(n in gseen for n in g)/len(g))
            for m in (3,5):
                top_own=[n for n,_ in own[u].most_common(m)]
                top_glob=[n for n,_ in glob.most_common(m)]
                res[f'own_freq_m{m}'].append(sum(n in top_own for n in g)/len(g))
                res[f'glob_freq_m{m}'].append(sum(n in top_glob for n in g)/len(g))
        for n in g:
            own[u][n]+=1; glob[n]+=1; ownseen[u].add(n); gseen.add(n)
    print(f"\n[{label}] later sessions {nsess}, users {len(users_later)}")
    for kx,v in res.items(): print(f"  {kx}: coverage of the session's selected names = {sum(v)/len(v):.3f}")
run(lambda n:True,"all selected names")
run(ismcp,"MCP names only")
run(lambda n:not ismcp(n),"non-MCP names only (deferred built-ins)")
# usable test set sizes
for lab,f in (("MCP",ismcp),("all",lambda n:True)):
    cnt=collections.Counter(k[0] for k in sel if any(f(n) for n in sel[k]))
    print(f"users with >=3 {lab} sessions: {sum(1 for c in cnt.values() if c>=3)}; sessions after their 2nd: {sum(max(0,c-2) for c in cnt.values())}")
