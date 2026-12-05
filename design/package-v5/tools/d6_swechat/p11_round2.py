import duckdb, collections, statistics, json, re
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/swechat"
con=duckdb.connect()
con.execute("SET memory_limit='5GB'; SET threads=4;")
con.execute(f"SET temp_directory='{D}/.duckdb_tmp'; SET max_temp_directory_size='15GB';")
raw=f"'{D}/conversations.parquet'"
# C1 catalogue sizes where recorded: structure only
rows=con.execute(f"select content from {raw} where turn_type='other:llm.tools_snapshot'").fetchall()
cnt=[]; keys=collections.Counter()
for (c,) in rows:
    try:
        j=json.loads(c)
    except Exception: continue
    for k,v in j.items():
        keys[k]+=1
    for k,v in j.items():
        if isinstance(v,list): cnt.append((k,len(v)))
print("Kimi snapshots:", len(rows), "top-level keys (names only):", sorted(keys.items())[:12])
bykey=collections.defaultdict(list)
for k,n in cnt: bykey[k].append(n)
for k,v in bykey.items(): print("  key",k,"list length median",statistics.median(v),"min",min(v),"max",max(v))
rows=con.execute(f"select content from {raw} where turn_type='other:codex:tool_search_output'").fetchall()
ns=[]
for (c,) in rows:
    try: j=json.loads(c)
    except Exception: continue
    def walk(o):
        if isinstance(o,dict):
            if 'tools' in o and isinstance(o['tools'],list): return len(o['tools'])
            for v in o.values():
                r=walk(v)
                if r is not None: return r
        elif isinstance(o,list):
            for v in o:
                r=walk(v)
                if r is not None: return r
        return None
    r=walk(j)
    if r is not None: ns.append(r)
print("Codex tool_search_output: parsed", len(ns), "of", len(rows), "tools per output median", statistics.median(ns) if ns else None, "p90", sorted(ns)[int(.9*len(ns))] if ns else None)
# C5 loads vs calls
load=con.execute(f"""select r.session_id, regexp_extract(r.tool_input_json,'select:([^"]+)',1) q from {raw} r join '{D}/sessions.parquet' s using(session_id) where r.turn_type='tool_use' and r.tool_name='ToolSearch' and r.tool_input_json like '%select:%' and s.agent='Claude Code'""").fetchall()
called=collections.defaultdict(set)
for sid,n in con.execute(f"select session_id, tool_name from '{D}/conv_slim.parquet' where turn_type='tool_use' group by 1,2").fetchall(): called[sid].add(n)
tot=hit=totm=hitm=0
for sid,q in load:
    for n in {x.strip() for x in q.split(',') if x.strip()}:
        tot+=1; ok=n in called[sid]; hit+=ok
        if n.startswith('mcp__'): totm+=1; hitm+=ok
print(f"loaded names later called in the same session: all {hit}/{tot}={hit/tot:.3f}; MCP {hitm}/{totm}={hitm/totm:.3f}")
# C6 per-user observed MCP footprint (lower bound on catalogue)
fp=con.execute(f"""select user_id, count(distinct tool_name) tools, count(distinct split_part(tool_name,'__',2)) servers from '{D}/conv_slim.parquet' where is_mcp and user_id is not null group by 1""").fetchall()
tl=[x[1] for x in fp]; sv=[x[2] for x in fp]
print("per-user observed MCP footprint (lower bound): users",len(fp),"tools median",statistics.median(tl),"p90",sorted(tl)[int(.9*len(tl))],"max",max(tl),"; server aliases median",statistics.median(sv),"p90",sorted(sv)[int(.9*len(sv))])
ss=con.execute(f"""select session_id, count(distinct tool_name) k, count(distinct split_part(tool_name,'__',2)) sv from '{D}/conv_slim.parquet' where is_mcp group by 1""").fetchall()
ks=[x[1] for x in ss]
print("distinct MCP tools per MCP session: median",statistics.median(ks),"p90",sorted(ks)[int(.9*len(ks))],"share >3",round(sum(k>3 for k in ks)/len(ks),3),"; sessions with >=2 server aliases",sum(x[2]>=2 for x in ss),"of",len(ss))
