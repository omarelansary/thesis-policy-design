import sys,re,json,collections
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from B_digest import *
tasks=sorted({k[2] for k in D})
# per run: does it call any list tool (show_/search_ with page_index param in its signature) w/o page_limit and w/o a page_index loop?
LISTT=re.compile(r'(\w+__(?:show|search)_\w+)\(')
res=collections.defaultdict(lambda:collections.Counter()); lst=collections.defaultdict(list)
for k in D:
    m,a,t=k
    bl=blocks(m,a,t)
    code='\n'.join(c for h,c,r in bl if not c.startswith("print('"))
    uses_list=bool(LISTT.search(code))
    nopl=uses_list and 'page_limit' not in code
    loop_pages='page_index' in code and ('while' in code or 'for page' in code or 'for p in' in code)
    trunc_risk=nopl and not loop_pages   # list tools called with default page size and no paging loop
    key=(m,'ON' if a==ON else 'OFF')
    res[key]['runs']+=1; res[key]['no_limit']+=nopl; res[key]['no_limit_no_loop']+=trunc_risk; res[key]['no_limit_no_loop_solved']+=trunc_risk and D[k]['solved']
    if trunc_risk: lst[key].append((t,D[k]['solved']))
for k,v in sorted(res.items()): print(k,dict(v))
for m in ['gl','gp','ds']:
    for a in ('ON','OFF'):
        print(m,a,'unsolved among no_limit_no_loop:',[t for t,s in lst[(m,a)] if not s])
