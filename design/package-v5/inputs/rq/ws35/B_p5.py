import sys,re,json,collections
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from B_digest import *
tasks=sorted({k[2] for k in D})
stat=collections.defaultdict(collections.Counter); hit={}
for k in D:
    m,a,t=k; bl=blocks(m,a,t); n5=0
    for h,c,r in bl:
        mm=re.search(r'print\((\w+__(?:show|search)_\w+)\(\*\*(\{.*?\})\)\)',c,re.S)
        if not mm: continue
        args=mm.group(2)
        if 'page_limit' in args or 'page_index' in args: continue
        try: j=json.loads(r)
        except Exception: continue
        if isinstance(j,list) and len(j)==5: n5+=1
    hit[k]=n5
    key=(m,'ON' if a==ON else 'OFF'); stat[key]['runs']+=1; stat[key]['runs_with_5']+=n5>0; stat[key]['solved_of_those']+=(n5>0 and D[k]['solved'])
for k,v in sorted(stat.items()): print(k,dict(v))
for m in ['gl','gp','ds']:
    print(m,'pairs differing solved, OFF has a default-page-5 result:',[t for t in tasks if D[(m,ON,t)]['solved']!=D[(m,OFF,t)]['solved'] and hit[(m,OFF,t)]>0],' ON has:',[t for t in tasks if D[(m,ON,t)]['solved']!=D[(m,OFF,t)]['solved'] and hit[(m,ON,t)]>0])
