import duckdb
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/swechat"
con=duckdb.connect()
con.execute("SET memory_limit='5GB'; SET threads=4;")
con.execute(f"SET temp_directory='{D}/.duckdb_tmp'; SET max_temp_directory_size='15GB';")
con.execute(f"create view s as select * from '{D}/sessions.parquet'")
con.execute(f"create view rp as select * from '{D}/repositories.parquet'")
con.execute(f"create view ck as select * from '{D}/checkpoints.parquet'")
con.execute(f"create view c as select * from '{D}/conv_slim.parquet'")
con.execute(f"""create temp table f as
 select s.session_id, s.repo_id, s.user_id, s.agent, coalesce(s.kind,'') kind, s.prompt_count, s.tool_call_count,
   (rp.license_type in ('MIT','Apache-2.0','ISC','BSD-3-Clause','BSD-2-Clause','MPL-2.0','Unlicense','0BSD','CC0-1.0')) permissive,
   (ck.commit_link_status='linked' and ck.commit_count>0) linked,
   coalesce((select max((bash_category ilike '%test%')::int) from c where c.session_id=s.session_id and c.turn_type='tool_use'),0) has_test,
   coalesce((select max(is_mcp::int) from c where c.session_id=s.session_id and c.turn_type='tool_use'),0) has_mcp,
   coalesce((select max((tool_name='ToolSearch')::int) from c where c.session_id=s.session_id and c.turn_type='tool_use'),0) has_ts
 from s left join rp using(repo_id) left join ck on ck.checkpoint_pk=s.canonical_checkpoint_pk""")
def line(label, cond):
    n,r,u=con.execute(f"select count(*), count(distinct repo_id), count(distinct user_id) from f where {cond}").fetchone()
    print(f"{label}: sessions {n}, repositories {r}, users {u}")
line("all sessions","true")
line("S1 Claude Code, normal kind","agent='Claude Code' and kind=''")
line("S2 + permissive licence","agent='Claude Code' and kind='' and permissive")
line("S3 + linked commit","agent='Claude Code' and kind='' and permissive and linked")
line("S4 + test/build command run","agent='Claude Code' and kind='' and permissive and linked and has_test=1")
line("S5 + at least one non-core need (ToolSearch or MCP)","agent='Claude Code' and kind='' and permissive and linked and has_test=1 and (has_ts=1 or has_mcp=1)")
line("S6 S5 without any MCP call (no external service)","agent='Claude Code' and kind='' and permissive and linked and has_test=1 and has_ts=1 and has_mcp=0")
line("S7 S6 with exactly one user prompt (simplest to convert)","agent='Claude Code' and kind='' and permissive and linked and has_test=1 and has_ts=1 and has_mcp=0 and prompt_count=1")
line("S8 S6 with a known user having >=2 such sessions (recurrence)","agent='Claude Code' and kind='' and permissive and linked and has_test=1 and has_ts=1 and has_mcp=0 and user_id in (select user_id from f where agent='Claude Code' and kind='' and permissive and linked and has_test=1 and has_ts=1 and has_mcp=0 group by 1 having count(*)>=2)")
print("top repository share within S6:", con.execute("select max(n)*1.0/sum(n) from (select count(*) n from f where agent='Claude Code' and kind='' and permissive and linked and has_test=1 and has_ts=1 and has_mcp=0 group by repo_id)").fetchone()[0])
print("S6 repositories with >=5 sessions:", con.execute("select count(*) from (select repo_id from f where agent='Claude Code' and kind='' and permissive and linked and has_test=1 and has_ts=1 and has_mcp=0 group by 1 having count(*)>=5)").fetchone()[0])
