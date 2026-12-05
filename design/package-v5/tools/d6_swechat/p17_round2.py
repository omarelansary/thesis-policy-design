import duckdb, statistics
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/swechat"
con=duckdb.connect()
con.execute("SET memory_limit='5GB'; SET threads=4;")
con.execute(f"SET temp_directory='{D}/.duckdb_tmp'; SET max_temp_directory_size='15GB';")
for cc,cr,o,label in ((1.25,0.1,5,"write 1.25x, read 0.1x, output 5x"),(1.0,1.0,5,"no cache discount, output 5x")):
    con.execute(f"""create or replace temp table resp as
     select r.session_id, r.response_id, max((r.tool_name='ToolSearch' and r.turn_type='tool_use')::int) has_ts,
        sum(coalesce(r.input_tokens,0)) i, sum(coalesce(r.cache_creation_input_tokens,0)) cc, sum(coalesce(r.cache_read_input_tokens,0)) cr, sum(coalesce(r.output_tokens,0)) o
     from '{D}/conversations.parquet' r join '{D}/sessions.parquet' s using(session_id)
     where s.agent='Claude Code' and r.response_id is not null and r.turn_type in ('tool_use','assistant_response','assistant_thinking')
     group by 1,2""")
    rows=con.execute(f"""select session_id, count(*) nresp, sum(i+{cc}*cc+{cr}*cr+{o}*o) b, sum(case when has_ts=1 then i+{cc}*cc+{cr}*cr+{o}*o else 0 end) bts, sum(has_ts) nts from resp group by 1 having sum(i+cc+cr+o)>0""").fetchall()
    sess=[(n,b,bts,nts) for _,n,b,bts,nts in rows]
    rate=[bts/b for n,b,bts,nts in sess]
    print(f"\n[{label}] Claude Code sessions with responses: {len(sess)}")
    print(f"  pooled share (A): {sum(x[2] for x in sess)/sum(x[1] for x in sess):.4f}; mean of session rates (B): {statistics.mean(rate):.4f}")
    with_ts=[(n,b,bts,nts) for n,b,bts,nts in sess if nts>0]
    r2=[bts/b for n,b,bts,nts in with_ts]
    q=lambda v,p: sorted(v)[int(p*len(v))]
    print(f"  sessions with a ToolSearch response: {len(with_ts)}; their rate: mean {statistics.mean(r2):.4f}, median {statistics.median(r2):.4f}, p90 {q(r2,.9):.4f}, p99 {q(r2,.99):.4f}")
    for lo,hi,name in ((0,15,"<=15 responses"),(16,50,"16-50"),(51,200,"51-200"),(201,10**9,">200")):
        g=[(b,bts,nts) for n,b,bts,nts in with_ts if lo<=n<=hi]
        if g: print(f"    {name}: sessions {len(g)}, mean rate {statistics.mean(x[1]/x[0] for x in g):.4f}, pooled {sum(x[1] for x in g)/sum(x[0] for x in g):.4f}, mean ToolSearch responses {statistics.mean(x[2] for x in g):.2f}")
