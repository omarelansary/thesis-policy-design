import sys,re,json
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from B_digest import *
def pg(m,a,t):
    bl=blocks(m,a,t)
    code='\n'.join(c for h,c,r in bl if not c.startswith("print('"))
    res='\n'.join(r for h,c,r in bl)
    n_pl=len(re.findall(r'page_limit',code))
    lims=sorted(set(re.findall(r'page_limit\s*=\s*(\d+)',code)))
    swallow=len(re.findall(r'except[^\n]*:\s*\n\s*(?:break|pass|continue)',code))
    short_break=re.findall(r'if len\(\w+\)\s*<\s*(\d+)',code)
    e422=len(re.findall(r'status code is 422',res))
    calls=re.findall(r'(\w+__(?:show|search)_\w+)\(([^)]*)\)',code)
    nopl=[n for n,args in calls if 'page_limit' not in args and 'page_index' in args]
    nopage=[n for n,args in calls if 'page_limit' not in args and 'page_index' not in args and 'id' not in args]
    return dict(page_limit_uses=n_pl,lims=lims,swallow=swallow,short_break=short_break,e422=e422,paged_noLimit=len(nopl),single_call_noPage=len(nopage))
if __name__=='__main__':
    m=sys.argv[1]
    for t in sys.argv[2:]:
        print(m,t,'ON ',pg(m,ON,t)); print(m,t,'OFF',pg(m,OFF,t))
