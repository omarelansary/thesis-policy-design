import duckdb, collections, statistics, random
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/swechat"
con=duckdb.connect()
rows=con.execute(f"""
 select s.user_id, r.session_id, epoch(s.created_at::TIMESTAMPTZ) t, s.repo_id, regexp_extract(r.tool_input_json,'select:([^"]+)',1) q
 from '{D}/conversations.parquet' r join '{D}/sessions.parquet' s using(session_id)
 where r.turn_type='tool_use' and r.tool_name='ToolSearch' and r.tool_input_json like '%select:%' and s.user_id is not null and s.agent='Claude Code'""").fetchall()
sel=collections.defaultdict(set); T={}; REPO={}
for u,sid,t,rp,q in rows:
    for n in q.split(','):
        n=n.strip()
        if n: sel[(u,sid)].add(n)
    T[(u,sid)]=t; REPO[(u,sid)]=rp
ks=sorted(sel,key=lambda k:T[k])
def top(c,m): return [n for n,_ in c.most_common(m)]
def cov(g,o): return sum(n in o for n in g)/len(g)
ismcp=lambda n:n.startswith('mcp__')
for frac in (0.5,0.7):
    cut=T[ks[int(frac*len(ks))]]
    for label,filt in (("all names",lambda n:True),("MCP only",ismcp)):
        own=collections.defaultdict(collections.Counter); glob=collections.Counter(); last_train={}
        for k in ks:
            if T[k]<cut:
                g=[n for n in sel[k] if filt(n)]
                for n in g: own[k[0]][n]+=1; glob[n]+=1
        rnd=random.Random(3); per=collections.defaultdict(lambda: collections.defaultdict(list)); n_test=0; n_nohist=0; n_all=0
        for k in ks:
            if T[k]<cut: continue
            g=[n for n in sel[k] if filt(n)]
            if not g: continue
            n_all+=1
            u=k[0]
            if not own[u]: n_nohist+=1; continue
            others=[x for x in own if x!=u and own[x]]
            per[u]['own'].append(cov(g,top(own[u],3))); per[u]['glob'].append(cov(g,top(glob,3)))
            per[u]['plc'].append(sum(cov(g,top(own[rnd.choice(others)],3)) for _ in range(20))/20)
            n_test+=1
        users=list(per)
        def ci(a,b=None,B=2000):
            r=random.Random(5); out=[]
            for _ in range(B):
                s=[r.choice(users) for _ in users]
                x=statistics.mean(statistics.mean(per[u][a]) for u in s)
                if b: x-=statistics.mean(statistics.mean(per[u][b]) for u in s)
                out.append(x)
            out.sort(); return out[50],out[1949]
        m=lambda a:statistics.mean(statistics.mean(per[u][a]) for u in users)
        print(f"\n[frozen history before the {int(frac*100)}% time point; {label}] test sessions scored {n_test}, users {len(users)}; test sessions without any history: {n_nohist} of {n_all}")
        for a in ('own','glob','plc'): print(f"  {a}: {m(a):.3f}")
        lo,hi=ci('own','plc'); print(f"  own minus placebo {m('own')-m('plc'):+.3f} (95% CI {lo:+.3f} to {hi:+.3f})")
        lo,hi=ci('own','glob'); print(f"  own minus global  {m('own')-m('glob'):+.3f} (95% CI {lo:+.3f} to {hi:+.3f})")
