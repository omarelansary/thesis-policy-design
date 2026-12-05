import duckdb, collections, statistics, random
D="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/swechat"
con=duckdb.connect()
con.execute("SET memory_limit='5GB'; SET threads=4;")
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
order=sorted(sel,key=lambda k:T[k])
ismcp=lambda n:n.startswith('mcp__')
def top(c,m): return [n for n,_ in c.most_common(m)]
def cov(g,offer): return sum(n in offer for n in g)/len(g)
def evaluate(filt,m,label,seed=1):
    rnd=random.Random(seed)
    own=collections.defaultdict(collections.Counter); glob=collections.Counter()
    ownrepo=collections.defaultdict(collections.Counter); repoall=collections.defaultdict(collections.Counter)
    users_seen=collections.Counter(k[0] for k in order if any(filt(n) for n in sel[k]))
    per=collections.defaultdict(lambda: collections.defaultdict(list))   # user -> policy -> list
    for k in order:
        u=k[0]; rp=REPO[k]; g=[n for n in sel[k] if filt(n)]
        if not g: continue
        if users_seen[u]>=2 and own[u]:
            others=[x for x in own if x!=u and own[x]]
            per[u]['own_user'].append(cov(g,top(own[u],m)))
            per[u]['global'].append(cov(g,top(glob,m)))
            per[u]['placebo_other_user'].append(sum(cov(g,top(own[rnd.choice(others)],m)) for _ in range(20))/20)
            if repoall[rp]: per[u]['repo_any'].append(cov(g,top(repoall[rp],m)))
            # separate person from project inside one repo
            others_in_repo=repoall[rp]-ownrepo[(u,rp)]
            if ownrepo[(u,rp)] and sum(others_in_repo.values())>0:
                per[u]['inrepo_own'].append(cov(g,top(ownrepo[(u,rp)],m)))
                per[u]['inrepo_others'].append(cov(g,top(+others_in_repo,m)))
        for n in g:
            own[u][n]+=1; glob[n]+=1; ownrepo[(u,rp)][n]+=1; repoall[rp][n]+=1
    users=list(per)
    def mean_over_users(pol, subset=None):
        us=[x for x in (subset or users) if per[x].get(pol)]
        return us,[statistics.mean(per[x][pol]) for x in us]
    def boot(pols,B=2000):
        rnd=random.Random(7); out=[]
        base=[x for x in users if all(per[x].get(p) for p in pols)]
        for _ in range(B):
            samp=[rnd.choice(base) for _ in base]
            out.append([statistics.mean(statistics.mean(per[x][p]) for x in samp) for p in pols])
        return base,out
    print(f"\n[{label}, m={m}] users scored {len(users)}, later sessions {sum(len(per[x]['own_user']) for x in users)}")
    for pol in ['own_user','repo_any','global','placebo_other_user']:
        us,v=mean_over_users(pol)
        b,o=boot([pol]) if us else ([],[])
        lo,hi=(sorted(x[0] for x in o)[int(.025*len(o))],sorted(x[0] for x in o)[int(.975*len(o))]) if o else (0,0)
        print(f"  {pol}: user-mean coverage {statistics.mean(v):.3f} (95% CI {lo:.3f} to {hi:.3f}), users {len(us)}")
    for a,b2 in [('own_user','placebo_other_user'),('own_user','global'),('inrepo_own','inrepo_others'),('own_user','repo_any')]:
        base,o=boot([a,b2])
        if not base: continue
        d=sorted(x[0]-x[1] for x in o); m0=statistics.mean(statistics.mean(per[x][a]) for x in base)-statistics.mean(statistics.mean(per[x][b2]) for x in base)
        print(f"  paired {a} minus {b2}: {m0:+.3f} (95% CI {d[int(.025*len(d))]:+.3f} to {d[int(.975*len(d))]:+.3f}), users {len(base)}")
for m in (3,5):
    evaluate(lambda n:True,m,"all names")
    evaluate(ismcp,m,"MCP only")
