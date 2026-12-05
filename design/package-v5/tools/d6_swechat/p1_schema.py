import duckdb, os, sys
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/swechat"
con=duckdb.connect()
con.execute("SET memory_limit='5GB'; SET threads=4;")
con.execute(f"SET temp_directory='{D}/.duckdb_tmp'; SET max_temp_directory_size='15GB';")
tabs=["checkpoints","context_events","conversations","conversations_subagents","repositories","session_logs","sessions","skill_definitions","skill_invocations","subagent_tasks"]
for t in tabs:
    f=f"{D}/{t}.parquet"
    n=con.execute(f"select count(*) from '{f}'").fetchone()[0]
    cols=con.execute(f"describe select * from '{f}'").fetchall()
    print(f"## {t}: rows={n} cols={len(cols)}")
    print("   "+", ".join(f"{c[0]}:{c[1]}" for c in cols))
