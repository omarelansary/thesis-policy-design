"""R3-A3 (AUTH-071 amendment 1): the content-free SWE-chat queries asked by the D6 owner (Q1 to Q3 here; Q4 is p24_corrected_accounting.py rerun).
Run from design/package-v5/inputs/pilot/local/swechat with .venv/bin/python -I (absolute paths). Output: counts and shares only; no ids, no text.
Claude Code sessions with a recorded API call count; bill proxy per response = input + 1.25 * cache_creation + 0.1 * cache_read + 5 * output (as p22 and p24).
Session length = api_call_count (bins 1-15, 16-60, 61+ as in D6's studies). 'Search response' = the API response whose output holds a ToolSearch tool_use (its own usage), as in p22 and p24;
'search call' = only the output tokens (weight 5) of such responses. A gap = time between the first rows of consecutive responses of a session (includes tool run time and user time)."""
import duckdb
D = "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/swechat"
con = duckdb.connect()
con.execute("SET memory_limit='4GB'; SET threads=3;")
con.execute(f"SET temp_directory='{D}/.duckdb_tmp'; SET max_temp_directory_size='15GB';")
con.execute(f"create temp table sl as select session_id, api_call_count a from '{D}/sessions.parquet' where agent='Claude Code' and api_call_count is not null and api_call_count>0")
con.execute(f"""create temp table resp as
 select r.session_id, r.response_id, min(r.timestamp) ts, max((r.tool_name='ToolSearch' and r.turn_type='tool_use')::int) has_ts,
        sum(coalesce(r.input_tokens,0)) i, sum(coalesce(r.cache_creation_input_tokens,0)) cc, sum(coalesce(r.cache_read_input_tokens,0)) cr, sum(coalesce(r.output_tokens,0)) o
 from '{D}/conversations.parquet' r join sl using(session_id)
 where r.response_id is not null and r.turn_type in ('tool_use','assistant_response','assistant_thinking') group by 1,2""")
con.execute("create temp table rb as select resp.*, sl.a, case when sl.a<=15 then '1-15' when sl.a<=60 then '16-60' else '61+' end bin, i+1.25*cc+0.1*cr+5*o v from resp join sl using(session_id)")
print("Q1  bill-weighted shares by session length (Claude Code sessions with a call count; bill from per-response usage)")
tot = con.execute("select sum(v), count(*), count(distinct session_id) from rb").fetchone()
print(f"  responses {tot[1]}, sessions {tot[2]}")
for b, v, n, s in con.execute("select bin, sum(v), count(*), count(distinct session_id) from rb group by 1 order by 1").fetchall():
    print(f"  bin {b}: share of bill {v/tot[0]:.3f}, share of sessions {s/tot[2]:.3f}, responses {n}")
i, cc, cr = con.execute("select sum(i),sum(cc),sum(cr) from rb").fetchone()
print(f"  pooled cached share of prompt tokens (cache_read / (input + creation + read)): {cr/(i+cc+cr):.3f}; creation share {cc/(i+cc+cr):.3f}")
print("\nQ2  share of the bill in search responses and in the search call (output part), by bin, at (r,w)=(0.1,1.25), output weight 5")
for b, v, vs, os_, ns, nt in con.execute("select bin, sum(v), sum(case when has_ts=1 then v else 0 end), sum(case when has_ts=1 then 5*o else 0 end), sum(has_ts), count(*) from rb group by 1 order by 1").fetchall():
    print(f"  bin {b}: search responses {vs/v:.4f} of the bin's bill (the call's output part {os_/v:.4f}); search responses {ns} of {nt} ({ns/nt:.4f})")
v, vs, os_ = con.execute("select sum(v), sum(case when has_ts=1 then v else 0 end), sum(case when has_ts=1 then 5*o else 0 end) from rb").fetchone()
print(f"  pooled: {vs/v:.4f} (output part {os_/v:.4f})")
print("\nQ3  idle gaps between consecutive responses within a session, and the cached share of the response after the gap")
con.execute("create temp table g as select session_id, bin, epoch(ts)-lag(epoch(ts)) over (partition by session_id order by ts) gap, cr, i, cc from rb")
n_s = con.execute("select count(distinct session_id) from rb").fetchone()[0]
for thr in (300, 3600):
    ns, ng, nn = con.execute(f"select count(distinct case when gap>{thr} then session_id end), sum((gap>{thr})::int), count(gap) from g").fetchone()
    print(f"  gap > {thr}s: sessions with at least one {ns/n_s:.3f}; gaps {ng} of {nn} ({ng/nn:.4f})")
for lo, hi in ((0, 30), (30, 300), (300, 3600), (3600, 1e12)):
    r = con.execute(f"select count(*), sum(cr), sum(i+cc+cr) from g where gap>={lo} and gap<{hi}").fetchone()
    print(f"  gap [{lo},{hi}) : responses {r[0]}, cached share of the response after {r[1]/r[2] if r[2] else float('nan'):.3f}")
