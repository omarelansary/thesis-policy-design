import duckdb
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/swechat"
con=duckdb.connect()
con.execute("SET memory_limit='5GB'; SET threads=4;")
con.execute(f"SET temp_directory='{D}/.duckdb_tmp'; SET max_temp_directory_size='15GB';")
con.execute(f"create view c as select * from '{D}/conv_slim.parquet'")
con.execute(f"create view s as select * from '{D}/sessions.parquet'")
con.execute(f"create view ce as select * from '{D}/context_events.parquet'")
con.execute(f"create view sl as select * from '{D}/session_logs.parquet'")
def q(title, sql, n=40):
    print("\n### "+title)
    r=con.execute(sql); cols=[d[0] for d in r.description]
    print(" | ".join(cols))
    for row in r.fetchmany(n):
        print(" | ".join("" if v is None else (f"{v:.3f}" if isinstance(v,float) else str(v)) for v in row))
q("AVAILABLE-TOOL markers by turn_type (rows, sessions)", "select turn_type, sum(has_deferred_marker::int) deferred_rows, count(distinct case when has_deferred_marker then session_id end) deferred_sessions, sum(has_schema_like::int) schema_rows, count(distinct case when has_schema_like then session_id end) schema_sessions from c group by 1 having sum(has_deferred_marker::int)>0 or sum(has_schema_like::int)>0 order by 2 desc",20)
q("context_events by event_type", "select event_type, count(*) n, count(distinct session_id) sessions from ce group by 1 order by 2 desc",20)
q("context_events names for tool/mcp/plugin-like events: counts only", "select event_type, count(distinct name) distinct_names from ce group by 1 order by 2 desc",20)
q("session_logs: context_md and metadata presence", "select count(*) n, sum((context_md is not null and length(context_md)>0)::int) ctx_md_nonempty, avg(length(context_md)) avg_len, sum((session_metadata_raw is not null and length(session_metadata_raw)>0)::int) meta_nonempty, avg(length(session_metadata_raw)) avg_meta_len from sl")
q("sessions: summary and context fields presence", "select count(*) n, sum((summary_intent is not null and summary_intent<>'')::int) sum_intent, sum((summary_outcome is not null and summary_outcome<>'')::int) sum_outcome, sum((summary_learnings is not null and summary_learnings<>'')::int) sum_learnings, sum((summary_friction is not null and summary_friction<>'')::int) sum_friction, sum((context_tokens is not null)::int) ctx_tokens, sum((context_window_size is not null)::int) ctx_win, sum((user_persona is not null)::int) persona, sum((session_success is not null)::int) success from s")
q("ToolSearch: calls, result rows joined by tool_call_id, result length", """
 with ts as (select session_id, tool_call_id, turn_number from c where turn_type='tool_use' and tool_name='ToolSearch'),
      r as (select tool_call_id, clen from c where turn_type='tool_result')
 select count(*) calls, count(r.tool_call_id) with_result, avg(r.clen) avg_result_len, quantile_cont(r.clen,0.5) med from ts left join r using(tool_call_id)""")
q("MCP sessions: ToolSearch before first MCP call?", """
 with m as (select session_id, min(turn_number) first_mcp from c where turn_type='tool_use' and is_mcp group by 1),
      t as (select session_id, min(turn_number) first_ts from c where turn_type='tool_use' and tool_name='ToolSearch' group by 1)
 select count(*) mcp_sessions, sum((t.first_ts is not null and t.first_ts<m.first_mcp)::int) toolsearch_before_mcp, sum((t.first_ts is not null)::int) any_toolsearch from m left join t using(session_id)""")
q("tool_result length / truncation", "select count(*) results, max(clen) max_len, sum((clen>=10000)::int) ge10k, sum((clen=10000)::int) eq10k, quantile_cont(clen,0.5) med, quantile_cont(clen,0.9) p90, quantile_cont(clen,0.99) p99 from c where turn_type='tool_result'")
q("tool_input length", "select count(*) rows, max(ilen) max_len, quantile_cont(ilen,0.99) p99, sum((ilen is null)::int) null_input from c where turn_type='tool_use'")
q("users: sessions per user", """
 with u as (select user_id, count(*) n from s where user_id is not null group by 1)
 select count(*) users, sum((n>=2)::int) ge2, sum((n>=5)::int) ge5, sum((n>=10)::int) ge10, sum((n>=20)::int) ge20, sum((n>=50)::int) ge50, quantile_cont(n,0.5) med, quantile_cont(n,0.9) p90, max(n) maxn, sum(n) total_sessions from u""")
q("concentration: share of sessions from top users and repos", """
 with u as (select user_id, count(*) n from s group by 1 order by 2 desc), r as (select repo_id, count(*) n from s group by 1 order by 2 desc),
 tu as (select sum(n) x from (select n from u limit 1)), tu5 as (select sum(n) x from (select n from u limit 5)), tr as (select sum(n) x from (select n from r limit 1)), tr5 as (select sum(n) x from (select n from r limit 5))
 select (select count(*) from s) total, tu.x top1_user, tu5.x top5_users, tr.x top1_repo, tr5.x top5_repos, (select count(*) from s where user_id is null) null_user from tu,tu5,tr,tr5""")
q("user span (days) for users with >=2 sessions", "with u as (select user_id, count(*) n, date_diff('day', min(created_at), max(created_at)) span from s where user_id is not null group by 1) select quantile_cont(span,0.25) q25, quantile_cont(span,0.5) med, quantile_cont(span,0.75) q75, max(span) maxspan from u where n>=2")
q("session start by month", "select strftime(created_at,'%Y-%m') month, count(*) from s group by 1 order by 1",20)
q("tool calls per session (sessions with tool use)", "with x as (select session_id, count(*) n, count(distinct tool_name) d from c where turn_type='tool_use' group by 1) select count(*) sessions, quantile_cont(n,0.5) med_calls, quantile_cont(n,0.9) p90_calls, quantile_cont(d,0.5) med_distinct, quantile_cont(d,0.9) p90_distinct from x")
q("memory/instruction-file touches (counts only)", """
 select 'tool_use on memory/instruction file' what, count(*) n, count(distinct session_id) sessions, count(distinct user_id) users from c where turn_type='tool_use' and fp_memoryfile
 union all select 'Write/Edit-type on such file', count(*), count(distinct session_id), count(distinct user_id) from c where turn_type='tool_use' and fp_memoryfile and tool_name in ('Write','Edit','write','edit','MultiEdit','apply_patch')
 union all select 'rows mentioning instruction files', count(*), count(distinct session_id), count(distinct user_id) from c where mentions_instrfile
 union all select 'rows mentioning MEMORY.md', count(*), count(distinct session_id), count(distinct user_id) from c where mentions_memory_md""")
