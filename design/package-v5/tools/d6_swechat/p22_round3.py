import duckdb, statistics
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/swechat"
con=duckdb.connect()
con.execute("SET memory_limit='5GB'; SET threads=4;")
con.execute(f"SET temp_directory='{D}/.duckdb_tmp'; SET max_temp_directory_size='15GB';")
con.execute(f"""create temp table resp as
 select r.session_id, r.response_id, max((r.tool_name='ToolSearch' and r.turn_type='tool_use')::int) has_ts, count(*) filter (where r.turn_type='tool_use') ncalls,
        sum(coalesce(r.input_tokens,0)) i, sum(coalesce(r.cache_creation_input_tokens,0)) cc, sum(coalesce(r.cache_read_input_tokens,0)) cr, sum(coalesce(r.output_tokens,0)) o
 from '{D}/conversations.parquet' r join '{D}/sessions.parquet' s using(session_id)
 where s.agent='Claude Code' and r.response_id is not null and r.turn_type in ('tool_use','assistant_response','assistant_thinking')
 group by 1,2""")
con.execute(f"create temp table sl as select session_id, api_call_count a from '{D}/sessions.parquet' where agent='Claude Code' and api_call_count is not null")
def cls(a): return 3 if a<=5 else 10 if a<=15 else 30 if a<=60 else 100
rows=con.execute("select sl.a, resp.i, resp.cc, resp.cr, resp.o, resp.ncalls from resp join sl using(session_id) where has_ts=1 and ncalls=1").fetchall()
import collections
by=collections.defaultdict(list); outs=collections.defaultdict(list)
for a,i,cc,cr,o,n in rows:
    v=i+1.25*cc+0.1*cr+5*o
    by[cls(a)].append(v); outs[cls(a)].append(o)
print("Observed marginal cost of one single-call ToolSearch response (input-token equivalents; cache read 0.1x, write 1.25x, output 5x)")
tab={}
for T in (3,10,30,100):
    v=by[T]
    if v:
        tab[T]=statistics.mean(v)
        print(f"  class T~{T}: responses {len(v)}, mean {statistics.mean(v):,.0f}, median {statistics.median(v):,.0f}, mean output tokens {statistics.mean(outs[T]):,.0f}")
H={'naive own top-3':{3:.038,10:.066,30:.136,100:.312},'own kNN sim>=0.3':{3:.112,10:.140,30:.239,100:.437},'habit-gated 35%':{3:.115,10:.163,30:.310,100:.524}}
print("\nBreak-even recomputed with the OBSERVED search cost V (seed carries d tokens: written once at 1.25, read T-1 times at 0.1; h* = c_seed / V, K=1 equivalent)")
for d in (150,400,750):
    print(f"  tool definition size d={d} tokens:")
    for T in (3,10,30,100):
        if T in tab:
            c=d*(1.25+(T-1)*0.1); hs=c/tab[T]
            print(f"    T~{T}: c_seed {c:,.0f}, V {tab[T]:,.0f}, h*_obs {hs:.3f}; h of naive {H['naive own top-3'][T]:.3f}, kNN {H['own kNN sim>=0.3'][T]:.3f}, gated35 {H['habit-gated 35%'][T]:.3f}")
