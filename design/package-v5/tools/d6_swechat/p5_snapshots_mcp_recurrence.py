import duckdb
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/swechat"
con=duckdb.connect()
con.execute("SET memory_limit='5GB'; SET threads=4;")
con.execute(f"SET temp_directory='{D}/.duckdb_tmp'; SET max_temp_directory_size='15GB';")
con.execute(f"create view c as select * from '{D}/conv_slim.parquet'")
con.execute(f"create view s as select * from '{D}/sessions.parquet'")
con.execute(f"create view raw as select * from '{D}/conversations.parquet'")
def q(title, sql, n=40):
    print("\n### "+title)
    r=con.execute(sql); cols=[d[0] for d in r.description]
    print(" | ".join(cols))
    for row in r.fetchmany(n):
        print(" | ".join("" if v is None else (f"{v:.3f}" if isinstance(v,float) else str(v)) for v in row))
q("session start by month", "select strftime(created_at,'%Y-%m') mth, count(*) n from s group by 1 order by 1",20)
q("tool calls per session (tool-using sessions)", "with x as (select session_id, count(*) n, count(distinct tool_name) d from c where turn_type='tool_use' group by 1) select count(*) sessions, quantile_cont(n,0.5) med_calls, quantile_cont(n,0.9) p90_calls, quantile_cont(d,0.5) med_distinct, quantile_cont(d,0.9) p90_distinct from x")
q("memory/instruction-file touches (counts only)", """
 select 'tool_use on memory/instruction file' what, count(*) n, count(distinct session_id) sessions, count(distinct user_id) users from c where turn_type='tool_use' and fp_memoryfile
 union all select 'Write/Edit-type on such file', count(*), count(distinct session_id), count(distinct user_id) from c where turn_type='tool_use' and fp_memoryfile and tool_name in ('Write','Edit','write','edit','MultiEdit','apply_patch')
 union all select 'rows mentioning instruction files', count(*), count(distinct session_id), count(distinct user_id) from c where mentions_instrfile
 union all select 'rows mentioning MEMORY.md', count(*), count(distinct session_id), count(distinct user_id) from c where mentions_memory_md""")
q("tools_snapshot rows: which agent, structure (keys/lengths only)", """
 select s.agent, count(*) rows, count(distinct r.session_id) sessions, quantile_cont(length(r.content),0.5) med_len, max(length(r.content)) max_len
 from raw r join s using(session_id) where r.turn_type='other:llm.tools_snapshot' group by 1 order by 2 desc""")
q("tools_snapshot: json shape", """
 select json_type(content) t, count(*) n, quantile_cont(json_array_length(content),0.5) med_arr from raw where turn_type='other:llm.tools_snapshot' group by 1""")
q("codex tool_search_output: rows, sessions, length", "select count(*) n, count(distinct session_id) sessions, quantile_cont(length(content),0.5) med_len from raw where turn_type='other:codex:tool_search_output'")
q("null user_id sessions by agent and kind", "select agent, coalesce(kind,'') kind, count(*) n from s where user_id is null group by 1,2 order by 3 desc",12)
# MCP recurrence per user (own earlier sessions vs other users' earlier sessions)
con.execute("""
create temp table mt as
 select s.user_id, c.session_id, s.created_at t, c.tool_name
 from c join s using(session_id) where c.turn_type='tool_use' and c.is_mcp and s.user_id is not null group by 1,2,3,4""")
q("MCP tool-instances in sessions with a known user", "select count(*) instances, count(distinct user_id) users, count(distinct session_id) sessions, count(distinct tool_name) tools from mt")
con.execute("""
create temp table ufs as select user_id, tool_name, min(t) fs from mt group by 1,2;
create temp table tg as select tool_name, list(fs order by fs) fl, list(user_id order by fs) ul from ufs group by 1;
create temp table inst as
 select m.user_id, m.session_id, m.t, m.tool_name, u.fs own_fs,
        case when len(g.fl)>=2 then (case when g.ul[1]=m.user_id then g.fl[2] else g.fl[1] end) else null end other_fs
 from mt m join ufs u using(user_id, tool_name) join tg g using(tool_name);
""")
q("MCP recurrence: instance-level (own earlier session / other users' earlier / either)", """
 select count(*) instances,
  avg((own_fs < t)::int) own_earlier,
  avg((coalesce(other_fs < t,false))::int) other_earlier,
  avg(((own_fs < t) or coalesce(other_fs < t,false))::int) either_earlier,
  avg((not (own_fs<t) and coalesce(other_fs<t,false))::int) only_other
 from inst""")
q("MCP recurrence: restricted to users with >=2 MCP sessions", """
 with us as (select user_id from mt group by 1 having count(distinct session_id)>=2)
 select count(*) instances, count(distinct user_id) users, avg((own_fs < t)::int) own_earlier, avg((coalesce(other_fs < t,false))::int) other_earlier
 from inst where user_id in (select user_id from us)""")
q("MCP recurrence: session-level, users with >=2 MCP sessions; later sessions only", """
 with us as (select user_id from mt group by 1 having count(distinct session_id)>=2),
 ses as (select user_id, session_id, t, count(*) k, sum((own_fs<t)::int) own_hit, sum(coalesce(other_fs<t,false)::int) oth_hit from inst where user_id in (select user_id from us) group by 1,2,3),
 rk as (select *, row_number() over (partition by user_id order by t) rn from ses)
 select count(*) later_sessions, avg((own_hit>0)::int) any_own_repeat, avg((own_hit=k)::int) all_own_repeat, avg((oth_hit>0)::int) any_other_repeat, avg((oth_hit=k)::int) all_other_repeat, avg(own_hit*1.0/k) mean_own_cov, avg(oth_hit*1.0/k) mean_other_cov from rk where rn>1""")
q("MCP tools by number of distinct users (shareability)", "select case when u=1 then '1' when u<5 then '2-4' when u<20 then '5-19' else '20+' end users_bucket, count(*) tools, sum(n) calls from (select tool_name, count(distinct user_id) u, count(*) n from mt group by 1) group by 1 order by 1")
