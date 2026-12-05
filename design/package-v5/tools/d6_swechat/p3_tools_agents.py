import duckdb
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/swechat"
con=duckdb.connect()
con.execute("SET memory_limit='5GB'; SET threads=4;")
con.execute(f"SET temp_directory='{D}/.duckdb_tmp'; SET max_temp_directory_size='15GB';")
con.execute(f"create view c as select * from '{D}/conv_slim.parquet'")
con.execute(f"create view s as select * from '{D}/sessions.parquet'")
def q(title, sql, n=40):
    print("\n### "+title)
    r=con.execute(sql); cols=[d[0] for d in r.description]
    print(" | ".join(cols))
    for row in r.fetchmany(n):
        print(" | ".join("" if v is None else (f"{v:.3f}" if isinstance(v,float) else str(v)) for v in row))
q("turn_type counts", "select turn_type, count(*) n, count(distinct session_id) sess from c group by 1 order by 2 desc")
q("agent: sessions / users / tool calls", "select s.agent, count(*) sessions, count(distinct s.user_id) users, sum(s.tool_call_count) tool_calls from s group by 1 order by 2 desc")
q("session kind / flags", "select coalesce(kind,'(null)') kind, compact_transcript_delta_only dlt, count(*) from s group by 1,2 order by 3 desc")
q("tool_use rows: totals", "select count(*) tool_use_rows, count(distinct tool_name) distinct_tools, count(distinct session_id) sessions, sum(is_mcp::int) mcp_rows, count(distinct case when is_mcp then session_id end) mcp_sessions, count(distinct case when is_mcp then user_id end) mcp_users, count(distinct case when is_mcp then tool_name end) mcp_distinct_tools from c where turn_type='tool_use'")
q("top tool names by calls (names shown only if >=5 users)", """
 with t as (select tool_name, count(*) n, count(distinct user_id) u, count(distinct session_id) ss from c where turn_type='tool_use' and not is_mcp group by 1)
 select case when u>=5 then tool_name else '(other, <5 users)' end name, sum(n) calls, sum(ss) sessions, count(*) distinct_names from t group by 1 order by 2 desc""", 45)
q("tool_use by category and orchestration_kind", "select coalesce(category,'(null)') cat, coalesce(orchestration_kind,'(null)') orch, count(*) n from c where turn_type='tool_use' group by 1,2 order by 3 desc")
q("tool_result rows with tool_name null", "select count(*) rows, sum((tool_name is null)::int) null_tool_name from c where turn_type='tool_result'")
