import duckdb, collections, statistics, random
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/swechat"
con=duckdb.connect()
con.execute("SET memory_limit='5GB'; SET threads=4;")
con.execute(f"SET temp_directory='{D}/.duckdb_tmp'; SET max_temp_directory_size='15GB';")
def q(title, sql, n=30):
    print("\n### "+title)
    r=con.execute(sql); cols=[d[0] for d in r.description]
    print(" | ".join(cols))
    for row in r.fetchmany(n):
        print(" | ".join("" if v is None else (f"{v:.3f}" if isinstance(v,float) else str(v)) for v in row))
# E3: recurrence by recency of the user's previous qualifying session (does it survive a gap?)
rows=con.execute(f"""
 select s.user_id, r.session_id, epoch(s.created_at::TIMESTAMPTZ) t, regexp_extract(r.tool_input_json,'select:([^"]+)',1) q
 from '{D}/conversations.parquet' r join '{D}/sessions.parquet' s using(session_id)
 where r.turn_type='tool_use' and r.tool_name='ToolSearch' and r.tool_input_json like '%select:%' and s.user_id is not null and s.agent='Claude Code'""").fetchall()
sel=collections.defaultdict(set); T={}
for u,sid,t,qq in rows:
    for n in qq.split(','):
        n=n.strip()
        if n: sel[(u,sid)].add(n)
    T[(u,sid)]=t
order=sorted(sel,key=lambda k:T[k])
def top(c,m): return [n for n,_ in c.most_common(m)]
def cov(g,o): return sum(n in o for n in g)/len(g)
buckets=[("<1h",0,3600),("1h-1d",3600,86400),("1d-7d",86400,7*86400),(">7d",7*86400,1e12)]
for label,filt in (("all names",lambda n:True),("MCP only",lambda n:n.startswith('mcp__'))):
    own=collections.defaultdict(collections.Counter); last={}; res=collections.defaultdict(lambda: collections.defaultdict(list))
    glob=collections.Counter()
    for k in order:
        u=k[0]; g=[n for n in sel[k] if filt(n)]
        if not g: continue
        if own[u]:
            gap=T[k]-last[u]
            for b,lo,hi in buckets:
                if lo<=gap<hi:
                    res[b]['own'].append(cov(g,top(own[u],3))); res[b]['glob'].append(cov(g,top(glob,3)))
        for n in g: own[u][n]+=1; glob[n]+=1
        last[u]=T[k]
    print(f"\n[{label}] coverage at 3 offered by gap since the user's previous qualifying session")
    for b,_,_ in buckets:
        a=res[b]['own']
        if a: print(f"  {b}: sessions {len(a)}, own top3 {statistics.mean(a):.3f}, global top3 {statistics.mean(res[b]['glob']):.3f}")
# E1/E2: executable-validation feasibility, counts only
q("checkpoint to commit linkage", "select commit_link_status, count(*) n from '"+D+"/checkpoints.parquet' group by 1 order by 2 desc",8)
q("sessions with a linked commit (via canonical checkpoint)", f"select count(*) sessions, sum((c.commit_count>0)::int) with_commit, sum((c.commit_link_status='linked')::int) linked from '{D}/sessions.parquet' s left join '{D}/checkpoints.parquet' c on c.checkpoint_pk=s.canonical_checkpoint_pk")
q("repository licences (top, counts only)", f"select coalesce(license_type,'(null)') lic, count(*) repos, sum(num_sessions) sessions from '{D}/repositories.parquet' group by 1 order by 3 desc",10)
q("bash categories (tool_use)", f"select coalesce(bash_category,'(null)') b, count(*) n, count(distinct session_id) sessions from '{D}/conv_slim.parquet' where turn_type='tool_use' and bash_category is not null group by 1 order by 2 desc",10)
q("sessions with a test/build command, and with failing then passing result (heuristic)", f"""
 with tb as (select session_id, tool_call_id, turn_number from '{D}/conv_slim.parquet' where turn_type='tool_use' and bash_category ilike '%test%'),
 res as (select r.session_id, r.tool_call_id,
   (r.content ilike '%passed%' or r.content ilike '% ok %' or r.content ilike '%0 failed%' or r.content ilike '%tests pass%') as passish,
   (r.content ilike '%failed%' or r.content ilike '%FAIL%' or r.content ilike '%AssertionError%' or r.content ilike '%error:%') as failish
   from '{D}/conversations.parquet' r where r.turn_type='tool_result' and r.tool_call_id in (select tool_call_id from tb)),
 j as (select tb.session_id, tb.turn_number, res.passish, res.failish from tb join res using(tool_call_id)),
 f as (select session_id, min(case when failish and not passish then turn_number end) first_fail, max(case when passish and not failish then turn_number end) last_pass from j group by 1)
 select (select count(distinct session_id) from tb) sessions_with_test_cmd, count(*) sessions_with_result, sum((first_fail is not null)::int) with_fail, sum((first_fail is not null and last_pass>first_fail)::int) fail_then_pass, sum((first_fail is null and last_pass is not null)::int) pass_only from f""")
