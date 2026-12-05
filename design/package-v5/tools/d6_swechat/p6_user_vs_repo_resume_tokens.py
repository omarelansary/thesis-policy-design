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
# (a) user vs repo recurrence for MCP tools, Claude Code only
con.execute("""
create temp table mt as
 select s.user_id, s.repo_id, c.session_id, s.created_at t, c.tool_name
 from c join s using(session_id) where c.turn_type='tool_use' and c.is_mcp and s.user_id is not null and s.agent='Claude Code' group by 1,2,3,4,5;
create temp table f as
 select *, 
   min(t) over (partition by user_id, tool_name) u_first,
   min(t) over (partition by repo_id, tool_name) r_first,
   min(t) over (partition by tool_name) g_first
 from mt;
""")
q("MCP recurrence (Claude Code, known user): user vs repo vs anyone earlier", """
 select count(*) instances, count(distinct repo_id) repos, count(distinct user_id) users,
  avg((u_first<t)::int) user_earlier, avg((r_first<t)::int) repo_earlier, avg((g_first<t)::int) anyone_earlier,
  avg(((u_first<t) and not (r_first<t))::int) user_not_repo, avg(((r_first<t) and not (u_first<t))::int) repo_not_user
 from f""")
q("same, only repos with >=2 users having MCP sessions (separates user from repo)", """
 with ok as (select repo_id from mt group by 1 having count(distinct user_id)>=2)
 select count(*) instances, count(distinct repo_id) repos, avg((u_first<t)::int) user_earlier, avg((r_first<t)::int) repo_earlier,
  avg(((u_first<t) and not (r_first<t))::int) user_not_repo, avg(((r_first<t) and not (u_first<t))::int) repo_not_user from f where repo_id in (select repo_id from ok)""")
q("users with MCP sessions spanning >=2 repos", "select count(*) users_multi_repo from (select user_id from mt group by 1 having count(distinct repo_id)>=2)")
# (b) continuation summaries
q("continuation turns (compaction summaries as resume)", "select count(*) rows, count(distinct session_id) sessions, count(distinct user_id) users, quantile_cont(char_count,0.5) med_chars, quantile_cont(char_count,0.9) p90_chars from c where is_continuation")
# (c) token usage coverage and cache shares
q("session token fields (Claude Code)", """
 select count(*) sessions, sum((input_tokens is not null)::int) with_tokens,
  sum(input_tokens) in_tok, sum(cache_creation_tokens) cc, sum(cache_read_tokens) cr, sum(output_tokens) out_tok, sum(api_call_count) calls,
  sum(cache_read_tokens)*1.0/nullif(sum(input_tokens)+sum(cache_creation_tokens)+sum(cache_read_tokens),0) cache_read_share
 from s where agent='Claude Code'""")
q("per-session total tokens quantiles (Claude Code)", "select quantile_cont(input_tokens+cache_creation_tokens+cache_read_tokens,0.5) med_in_total, quantile_cont(output_tokens,0.5) med_out, quantile_cont(api_call_count,0.5) med_calls from s where agent='Claude Code' and input_tokens is not null")
# (d) gaps
q("inter-session gap per user (consecutive sessions by created_at)", """
 with g as (select user_id, created_at - lag(created_at) over (partition by user_id order by created_at) gap from s where user_id is not null)
 select count(gap) gaps, avg((gap< interval 1 hour)::int) lt_1h, avg((gap>= interval 1 hour and gap< interval 24 hour)::int) h1_24, avg((gap>= interval 24 hour)::int) ge_24h, quantile_cont(epoch(gap),0.5) med_sec from g""")
q("within-session idle gaps (consecutive rows)", """
 with g as (select session_id, timestamp - lag(timestamp) over (partition by session_id order by turn_number) gap from c where timestamp is not null)
 select count(gap) gaps, avg((gap> interval 5 minute)::int) gt_5m, avg((gap> interval 1 hour)::int) gt_1h, sum((gap> interval 1 hour)::int) n_gt_1h, count(distinct case when gap> interval 1 hour then session_id end) sessions_with_gt_1h from g""")
# (e) memory file use
q("Claude Code: memory/instruction file read within first 10 tool calls", """
 with tc as (select session_id, user_id, turn_number, fp_memoryfile, tool_name, row_number() over (partition by session_id order by turn_number) k from c where turn_type='tool_use'),
 m as (select session_id, user_id, min(case when fp_memoryfile then k end) first_k, max((fp_memoryfile and tool_name in ('Write','Edit','write','edit','MultiEdit'))::int) wrote from tc group by 1,2)
 select count(*) sessions, sum((first_k is not null)::int) touch_any, sum((first_k<=10)::int) touch_first10, sum(wrote) wrote_memfile, count(distinct case when first_k is not null then user_id end) users_touch, count(distinct case when wrote=1 then user_id end) users_wrote from m join s using(session_id) where s.agent='Claude Code'""")
# (f) ToolSearch query form (counts only)
q("ToolSearch query forms (counts only)", "select count(*) calls, sum((tool_input_json like '%select:%')::int) select_form, sum((tool_input_json like '%+%')::int) plus_form from raw where turn_type='tool_use' and tool_name='ToolSearch'")
# (g) language
q("prompt language", "select coalesce(language,'(null)') lang, count(*) n from raw where turn_type='user_prompt' group by 1 order by 2 desc",8)
