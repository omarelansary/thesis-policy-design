import duckdb, re, collections, statistics
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local"
con=duckdb.connect()
norm=lambda x: re.sub(r'[^a-z0-9]+','_',x.lower()).strip('_')
cat=con.execute(f"select server_name, package, tool_name, length(input_schema)+length(tool_description) sz from '{D}/mcp-public/data/tools.parquet'").fetchall()
by_tool=collections.defaultdict(set); servers=collections.defaultdict(set); size=collections.defaultdict(list)
for sn,pk,tn,sz in cat:
    by_tool[norm(tn)].add(norm(sn)); servers[norm(sn)].add(norm(tn)); size[norm(sn)].append(sz or 0)
pk={norm(sn):norm(p or '') for sn,p,_,_ in cat}
rows=con.execute(f"select tool_name, count(*) n, count(distinct user_id) u from '{D}/swechat/conv_slim.parquet' where turn_type='tool_use' and is_mcp group by 1").fetchall()
tot=0; m_tool=0; m_unique=0; m_strong=0; inst_strong_tools=[]
cnt_tools=len(rows); mt=mu=ms=0; strong_servers=collections.Counter()
for name,n,u in rows:
    parts=name.split('__',2)
    if len(parts)<3: continue
    alias,tool=norm(parts[1]),norm(parts[2])
    tot+=n
    if tool in by_tool:
        m_tool+=n; mt+=1
        if len(by_tool[tool])==1: m_unique+=n; mu+=1
        # strong: alias relates to a catalogue server (or package) that has this tool
        ok=[s for s in by_tool[tool] if alias and (alias in s or s in alias or alias in pk.get(s,'') )]
        if ok:
            m_strong+=n; ms+=1
            for s in ok: strong_servers[s]+=1
print(f"MCP tool names (distinct, with calls): {cnt_tools}; call instances: {tot}")
print(f"tool-name matches any public catalogue tool: names {mt} ({mt/cnt_tools:.3f}), calls {m_tool} ({m_tool/tot:.3f})")
print(f"... and the name is unique to one catalogue server: names {mu} ({mu/cnt_tools:.3f}), calls {m_unique} ({m_unique/tot:.3f})")
print(f"... and the alias also matches that server/package (strong): names {ms} ({ms/cnt_tools:.3f}), calls {m_strong} ({m_strong/tot:.3f})")
print("distinct public servers strongly matched:", len(strong_servers))
tc=[len(servers[s]) for s in strong_servers]
if tc: print("tools per strongly matched server: median",statistics.median(tc),"p90",sorted(tc)[int(.9*len(tc))],"max",max(tc))
sz=[sum(size[s]) for s in strong_servers]
if sz: print("schema+description characters per matched server: median",statistics.median(sz),"p90",sorted(sz)[int(.9*len(sz))])
print("catalogue totals: servers",len(servers),"tools",len(by_tool),"median tools per server",statistics.median([len(v) for v in servers.values()]))
