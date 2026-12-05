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

# (e) memory file use
q("Claude Code: memory/instruction file read within first 10 tool calls", """
 with tc as (select session_id, user_id, turn_number, fp_memoryfile, tool_name, row_number() over (partition by session_id order by turn_number) k from c where turn_type='tool_use'),
 m as (select session_id, user_id, min(case when fp_memoryfile then k end) first_k, max((fp_memoryfile and tool_name in ('Write','Edit','write','edit','MultiEdit'))::int) wrote from tc group by 1,2)
 select count(*) sessions, sum((first_k is not null)::int) touch_any, sum((first_k<=10)::int) touch_first10, sum(wrote) wrote_memfile, count(distinct case when first_k is not null then m.user_id end) users_touch, count(distinct case when wrote=1 then m.user_id end) users_wrote from m join s using(session_id) where s.agent='Claude Code'""")
# (f) ToolSearch query form (counts only)
q("ToolSearch query forms (counts only)", "select count(*) calls, sum((tool_input_json like '%select:%')::int) select_form, sum((tool_input_json like '%+%')::int) plus_form from raw where turn_type='tool_use' and tool_name='ToolSearch'")
# (g) language
q("prompt language", "select coalesce(language,'(null)') lang, count(*) n from raw where turn_type='user_prompt' group by 1 order by 2 desc",8)
