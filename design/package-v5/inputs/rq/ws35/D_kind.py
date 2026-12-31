import json,collections
d=json.load(open('/tmp/claude-1000/s/381466899023/scratchpad/D_steps.json'))
by={(r['agent'],r['model'],r['task']):r for r in d}
tasks=sorted({r['task'] for r in d})
def mean(a,m,ts,f='bill'):return sum(by[(a,m,t)][f] for t in ts)/len(ts)
for m in ('ds','gl','gp'):
  for lab,ts in (('all30',tasks),('no 76f2c72',[t for t in tasks if not t.startswith('76f2c72')]),('only 76f2c72',[t for t in tasks if t.startswith('76f2c72')]),('no 76f2c72_1,_2',[t for t in tasks if t not in('76f2c72_1','76f2c72_2')])):
    s=' '.join(f"{a[:6]} {mean(a,m,ts):6.1f}" for a in ('version 6','Executor','code-only'))
    sv=' '.join(f"{a[:6]} {sum(by[(a,m,t)]['solved'] for t in ts)}/{len(ts)}" for a in ('version 6','Executor','code-only'))
    print(m,lab.ljust(18),s,'|',sv)
# win counts
for m in ('ds','gl','gp'):
  for a in ('Executor','code-only'):
    w=sum(1 for t in tasks if by[(a,m,t)]['bill']<by[('version 6',m,t)]['bill'])
    print(m,a,'cheaper than v6 on',w,'of 30 tasks; median diff',sorted(by[(a,m,t)]['bill']-by[('version 6',m,t)]['bill'] for t in tasks)[15])
