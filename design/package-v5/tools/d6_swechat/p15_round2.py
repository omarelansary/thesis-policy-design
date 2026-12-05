import duckdb
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/swechat"
con=duckdb.connect()
con.execute("SET memory_limit='5GB'; SET threads=4;")
con.execute(f"SET temp_directory='{D}/.duckdb_tmp'; SET max_temp_directory_size='15GB';")
def q(title, sql, n=30):
    print("\n### "+title)
    r=con.execute(sql); cols=[d[0] for d in r.description]
    print(" | ".join(cols))
    for row in r.fetchmany(n):
        print(" | ".join("" if v is None else (f"{v:.4f}" if isinstance(v,float) else str(v)) for v in row))
con.execute(f"""create temp table resp as
 select r.session_id, r.response_id, max((r.tool_name='ToolSearch' and r.turn_type='tool_use')::int) has_ts, count(*) filter (where r.turn_type='tool_use') ncalls,
        sum(coalesce(r.input_tokens,0)) i, sum(coalesce(cache_creation_input_tokens,0)) cc, sum(coalesce(cache_read_input_tokens,0)) cr, sum(coalesce(r.output_tokens,0)) o
 from '{D}/conversations.parquet' r join '{D}/sessions.parquet' s using(session_id)
 where s.agent='Claude Code' and r.response_id is not null and r.turn_type in ('tool_use','assistant_response','assistant_thinking')
 group by 1,2""")
q("responses with a ToolSearch call: count, alone in the response, token placement", "select count(*) responses, sum((ncalls=1)::int) single_call, sum(((i+cc+cr+o)>0)::int) with_tokens from resp where has_ts=1")
for cc,cr,o,label in ((1.25,0.1,5,"cache write 1.25x, read 0.1x, output 5x"),(1.25,0.1,3,"cache write 1.25x, read 0.1x, output 3x"),(1.0,1.0,5,"no cache discount, output 5x")):
    q(f"ToolSearch responses as a share of Claude Code session bill proxy ({label})", f"""
     with p as (select session_id, has_ts, i + {cc}*cc + {cr}*cr + {o}*o b from resp)
     select sum(case when has_ts=1 then b end)/sum(b) share_all_responses, count(distinct case when has_ts=1 then session_id end) sessions, sum(case when has_ts=1 then b end)/sum(case when session_id in (select session_id from p where has_ts=1) then b end) share_in_sessions_with_toolsearch from p""")
