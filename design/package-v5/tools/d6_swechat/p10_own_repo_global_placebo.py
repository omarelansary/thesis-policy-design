import duckdb, collections, statistics
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/swechat"
con=duckdb.connect()
con.execute("SET memory_limit='5GB'; SET threads=4;")
con.execute(f"SET temp_directory='{D}/.duckdb_tmp'; SET max_temp_directory_size='15GB';")
rows=con.execute(f"""
 select s.user_id, r.session_id, epoch(s.created_at::TIMESTAMPTZ) t, s.repo_id, regexp_extract(r.tool_input_json,'select:([^"]+)',1) q
 from '{D}/conversations.parquet' r join '{D}/sessions.parquet' s using(session_id)
 where r.turn_type='tool_use' and r.tool_name='ToolSearch' and r.tool_input_json like '%select:%' and s.user_id is not null and s.agent='Claude Code'
""").fetchall()
# (user, session) -> set of selected names
sel=collections.defaultdict(set); T={}
REPO={}
for u,sid,t,rp,q in rows:
    REPO[(u,sid)]=rp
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

import random
def run(filt, label):
    own=collections.defaultdict(collections.Counter); repo=collections.defaultdict(collections.Counter); glob=collections.Counter()
    ownseen=collections.defaultdict(set); reposeen=collections.defaultdict(set); gseen=set()
    res=collections.defaultdict(list); nsess=0; users_later=set(); rnd=random.Random(1)
    cnt=collections.Counter(k[0] for k in order if any(filt(n) for n in sel[k]))
    for k in order:
        u=k[0]; rp=REPO[k]; g=[n for n in sel[k] if filt(n)]
        if not g: continue
        if cnt[u]>=2 and ownseen[u]:
            nsess+=1; users_later.add(u)
            others=[x for x in own if x!=u and own[x]]
            for m in (3,):
                top_own=[n for n,_ in own[u].most_common(m)]
                top_glob=[n for n,_ in glob.most_common(m)]
                top_repo=[n for n,_ in repo[rp].most_common(m)]
                res['own_user_top3'].append(sum(n in top_own for n in g)/len(g))
                res['own_repo_top3 (any user in the repo)'].append(sum(n in top_repo for n in g)/len(g))
                res['global_top3'].append(sum(n in top_glob for n in g)/len(g))
                pl=[]
                for _ in range(20):
                    o=rnd.choice(others); tp=[n for n,_ in own[o].most_common(m)]
                    pl.append(sum(n in tp for n in g)/len(g))
                res['placebo: another user\'s own top3 (20 draws)'].append(sum(pl)/len(pl))
        for n in g:
            own[u][n]+=1; repo[rp][n]+=1; glob[n]+=1; ownseen[u].add(n); gseen.add(n)
    print(f"\n[{label}] later sessions {nsess}, users {len(users_later)}")
    for kx,v in res.items(): print(f"  {kx}: {sum(v)/len(v):.3f}")
run(lambda n:True,"all selected names")
run(ismcp,"MCP names only")
