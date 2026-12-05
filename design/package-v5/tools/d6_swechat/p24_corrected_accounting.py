import duckdb, collections, statistics, math, re
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/swechat"
con=duckdb.connect()
con.execute("SET memory_limit='5GB'; SET threads=4;")
con.execute(f"SET temp_directory='{D}/.duckdb_tmp'; SET max_temp_directory_size='15GB';")
ses=con.execute(f"select session_id, user_id, epoch(created_at::TIMESTAMPTZ) t, input_tokens+1.25*cache_creation_tokens+0.1*cache_read_tokens+5*output_tokens bill from '{D}/sessions.parquet' where agent='Claude Code' and user_id is not null and created_at is not null and input_tokens is not null and (input_tokens+cache_creation_tokens+cache_read_tokens+output_tokens)>0").fetchall()
S={sid:(u,t,float(b)) for sid,u,t,b in ses if b and float(b)>0}
# response ordinals, response bill, calls per response, ToolSearch select calls
con.execute(f"""create temp table resp as
 select session_id, response_id, min(turn_number) tn, count(*) filter (where turn_type='tool_use') ncalls,
        sum(coalesce(input_tokens,0)+1.25*coalesce(cache_creation_input_tokens,0)+0.1*coalesce(cache_read_input_tokens,0)+5*coalesce(output_tokens,0)) v
 from '{D}/conversations.parquet' where response_id is not null and turn_type in ('tool_use','assistant_response','assistant_thinking') group by 1,2""")
con.execute("create temp table ord as select session_id, response_id, ncalls, v, row_number() over (partition by session_id order by tn) k, count(*) over (partition by session_id) T from resp")
rows=con.execute(f"""select r.session_id, regexp_extract(r.tool_input_json,'select:([^"]+)',1) q, o.v, o.ncalls, o.k, o.T
 from '{D}/conversations.parquet' r join ord o using(session_id, response_id) where r.turn_type='tool_use' and r.tool_name='ToolSearch' and r.tool_input_json like '%select:%'""").fetchall()
calls=collections.defaultdict(list)
for sid,q,v,n,k,T in rows:
    if sid in S: calls[sid].append(({x.strip() for x in q.split(',') if x.strip()}, float(v)/max(n,1), int(k), int(T)))
Tses={}
for sid,_,_,_,T in [(r[0],0,0,0,r[5]) for r in rows]: Tses[sid]=T
Tall=dict(con.execute("select session_id, max(T) from ord group by 1").fetchall())
# first prompt vectors for kNN
first={sid:(txt or '') for sid,txt in con.execute(f"select session_id, substr(content,1,3000) from '{D}/conversations.parquet' where turn_type='user_prompt' and is_first_turn").fetchall()}
tok=lambda s:re.findall(r"[a-z][a-z0-9_]{2,}",s.lower())
docs={sid:collections.Counter(tok(first.get(sid,''))) for sid in S}
df=collections.Counter()
for c in docs.values():
    for w in c: df[w]+=1
N=len(docs); idf={w:math.log((N+1)/(d+1))+1 for w,d in df.items()}
vec={}
for sid,c in docs.items():
    v={w:(1+math.log(n))*idf[w] for w,n in c.items()}
    top=sorted(v.items(),key=lambda kv:-kv[1])[:30]; nm=math.sqrt(sum(x*x for _,x in top)) or 1.0
    vec[sid]={w:x/nm for w,x in top}
def sim(a,b):
    if len(a)>len(b): a,b=b,a
    return sum(x*b.get(w,0) for w,x in a.items())
dnames={sid:set().union(*[c[0] for c in calls.get(sid,[])]) if calls.get(sid) else set() for sid in S}
byuser=collections.defaultdict(list)
for sid,(u,t,b) in S.items(): byuser[u].append((t,sid))
def run(policy,d,label,w=1.25,r=0.1,credit=1.0):
    bill=save=carry_used=carry_unused=0.0; n=ns=0; deltas=[]; losses=0
    for u,L in byuser.items():
        L.sort(); H=[]; cnt=collections.Counter()
        for t,sid in L:
            g=dnames[sid]; b=S[sid][2]; T=Tall.get(sid,1)
            if H and cnt:
                seeds=policy(sid,H,cnt)
                n+=1; bill+=b
                if seeds:
                    ns+=1; sv=0.0; cu=0.0; cn=0.0
                    first_k={}
                    for names,v,k,TT in calls.get(sid,[]):
                        for x in names: first_k.setdefault(x,k)
                        if names<=set(seeds): sv+=credit*v
                    for x in seeds:
                        if x in first_k: cu+=d*r*(first_k[x]-1)       # baseline loads it at request k: only the earlier carry is extra
                        else: cn+=d*(w+(T-1)*r)                        # baseline never loads it: full carry
                    save+=sv; carry_used+=cu; carry_unused+=cn; x_=(sv-cu-cn)/b; deltas.append(x_); losses+=x_<0
            H.append(sid)
            for x in g: cnt[x]+=1
    net=save-carry_used-carry_unused
    print(f"  {label} d={d} credit={credit}: later sessions {n}, with seeds {ns}; saved {save/bill*100:.2f}%, extra carry of used seeds {carry_used/bill*100:.2f}%, carry of unused seeds {carry_unused/bill*100:.2f}%, net {net/bill*100:+.2f}% (pooled); mean session net {statistics.mean(deltas)*100:+.2f}%; sessions with net loss {losses/len(deltas):.2f}")
def freq(tau,m=3):
    def f(sid,H,cnt):
        return [x for x,c in cnt.most_common(m) if c/len(H)>=tau]
    return f
def knn(minsim,k=3,m=3):
    def f(sid,H,cnt):
        v=vec[sid]; nb=sorted(((s_,sim(v,vec[s_])) for s_ in H),key=lambda x:-x[1])[:k]
        c=collections.Counter()
        for s_,sm in nb:
            if sm>=minsim:
                for x in dnames[s_]: c[x]+=sm
        return [x for x,_ in c.most_common(m)]
    return f
print("Corrected accounting. Seeds drawn only from names the user loaded through the search tool before (deferred names). Avoided cost: a search response is credited only if all names it loads are seeded. Cost: a used seed is charged only the extra carry from the first request to the request at which the baseline loads it; an unused seed is charged the full carry. Bill proxy: write 1.25, read 0.1, output 5.")
for d in (150,400,750):
    print(f"\n-- definition size d={d} tokens")
    for pol,label in ((freq(0.0),"naive own top-3"),(freq(0.35),"habit-gated 35%"),(freq(0.5),"habit-gated 50%"),(knn(0.3),"own kNN on first prompt (sim>=0.3)")):
        run(pol,d,label)
print("\n-- bound: credit only half of the observed search-response cost (the model might still need part of that response), d=400")
for pol,label in ((freq(0.0),"naive own top-3"),(freq(0.35),"habit-gated 35%"),(knn(0.3),"own kNN (sim>=0.3)")):
    run(pol,400,label,credit=0.5)
