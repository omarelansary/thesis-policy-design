import sys,re,json,collections
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from B_digest import *
tasks=sorted({k[2] for k in D})
stat=collections.defaultdict(lambda:collections.Counter())
flag={}
for k in D:
    m,a,t=k
    bl=blocks(m,a,t)
    code='\n'.join(c for h,c,r in bl if not c.startswith("print('"))
    ns=set(int(n) for n in re.findall(r'if len\(\w+\)\s*<\s*(\d+)',code))
    pls=set(int(n) for n in re.findall(r'page_limit\s*=\s*(\d+)',code))
    bad=any(n>5 and n not in pls for n in ns)   # break-on-short-page assumes bigger page than requested
    single=len(re.findall(r'page_limit',code))==0 and len(re.findall(r'page_index',code))==0
    flag[k]=bad
    key=(m,'ON' if a==ON else 'OFF')
    stat[key]['runs']+=1; stat[key]['bad']+=bad; stat[key]['bad_solved']+=bad and D[k]['solved']
    stat[key]['nolimit_at_all']+=(len(re.findall(r'page_limit',code))==0 and bool(re.search(r'__(show|search)_',code)))
for k,v in sorted(stat.items()): print(k,dict(v))
print('flagged OFF-lose/ON-win tasks per model:')
for m in ['gl','gp','ds']:
    print(m,[t for t in tasks if D[(m,ON,t)]['solved']!=D[(m,OFF,t)]['solved'] and flag[(m,OFF,t)]])
