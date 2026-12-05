import duckdb, collections, statistics
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/swechat"
con=duckdb.connect()
con.execute("SET memory_limit='5GB'; SET threads=4;")
con.execute(f"SET temp_directory='{D}/.duckdb_tmp'; SET max_temp_directory_size='15GB';")
ses=con.execute(f"select session_id, user_id, epoch(created_at::TIMESTAMPTZ) t, api_call_count, input_tokens+1.25*cache_creation_tokens+0.1*cache_read_tokens+5*output_tokens bill from '{D}/sessions.parquet' where agent='Claude Code' and user_id is not null and api_call_count is not null and created_at is not null and input_tokens is not null").fetchall()
S={sid:(u,t,a,float(b)) for sid,u,t,a,b in ses if b and float(b)>0}
# per ToolSearch call: names, response cost share
calls=collections.defaultdict(list)
rows=con.execute(f"""
 with resp as (select response_id, sum(coalesce(input_tokens,0)+1.25*coalesce(cache_creation_input_tokens,0)+0.1*coalesce(cache_read_input_tokens,0)+5*coalesce(output_tokens,0)) v, count(*) filter (where turn_type='tool_use') n
   from '{D}/conversations.parquet' where response_id is not null and turn_type in ('tool_use','assistant_response','assistant_thinking') group by 1)
 select r.session_id, regexp_extract(r.tool_input_json,'select:([^"]+)',1) q, resp.v/greatest(resp.n,1) v
 from '{D}/conversations.parquet' r join resp using(response_id) where r.turn_type='tool_use' and r.tool_name='ToolSearch' and r.tool_input_json like '%select:%'""").fetchall()
for sid,q,v in rows:
    if sid in S: calls[sid].append(({n.strip() for n in q.split(',') if n.strip()}, float(v)))
mcp=collections.defaultdict(set)
for sid,n in con.execute(f"select session_id, tool_name from '{D}/conv_slim.parquet' where turn_type='tool_use' and is_mcp group by 1,2").fetchall(): mcp[sid].add(n)
need=collections.defaultdict(set)
for sid,cl in calls.items():
    for names,_ in cl: need[sid]|=names
for sid,s_ in mcp.items(): need[sid]|=s_
byuser=collections.defaultdict(list)
for sid,(u,t,a,b) in S.items(): byuser[u].append((t,sid))
def seeds_freq(cnt,nprev,m,tau): return [n for n,c in cnt.most_common(m) if c/nprev>=tau]
def run(tau,d,label,m=3):
    tot_bill=0; tot_save=0; tot_cost=0; sess=0; sess_seeded=0; neg=0; deltas=[]
    for u,L in byuser.items():
        L.sort(); cnt=collections.Counter(); nprev=0
        for t,sid in L:
            g=need.get(sid,set()); _,_,a,b=S[sid]
            if nprev>0 and cnt:
                seeds=seeds_freq(cnt,nprev,m,tau)
                sess+=1; tot_bill+=b
                if seeds:
                    sess_seeded+=1
                    T=max(a,1)
                    cost=len(seeds)*d*(1.25+(T-1)*0.1)
                    save=sum(v for names,v in calls.get(sid,[]) if names<=set(seeds))
                    tot_cost+=cost; tot_save+=save; deltas.append((save-cost)/b)
            nprev+=1
            for n in g: cnt[n]+=1
    net=tot_save-tot_cost
    print(f"  {label}, d={d}: later sessions {sess}, with seeds {sess_seeded}; saved {tot_save/tot_bill*100:.2f}% of bill, seed carry {tot_cost/tot_bill*100:.2f}%, net {net/tot_bill*100:+.2f}% (pooled); mean per-session net {statistics.mean(deltas)*100:+.2f}%; sessions with net loss {sum(x<0 for x in deltas)/len(deltas):.2f}")
print("Trace-driven accounting under 'the same calls would be made'; saving = observed cost of ToolSearch responses whose names are ALL in the seed set; cost = seed definitions carried for the session; bill proxy: cache read 0.1x, write 1.25x, output 5x")
for tau,label in ((0.0,"naive own top-3"),(0.35,"habit-gated 35%"),(0.5,"habit-gated 50%")):
    for d in (150,400,750): run(tau,d,label)
