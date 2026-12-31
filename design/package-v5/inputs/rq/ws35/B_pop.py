import sys,re,json,collections
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from B_lib import *
res={}
for k,x in D.items():
    d=R+x['folder']+'/'; tag=x['folder'].split('/')[1]
    p=d+f'experiments/outputs/{tag}/tasks/{k[2]}/logs/environment_io.md'
    s=open(p).read()
    n422=len(re.findall(r'status code is 422',s))
    npl=len(re.findall(r'page_limit',s[:0]+s))  # placeholder
    lim=len(re.findall(r'less than or equal to 20|page_limit.{0,80}(?:le|<=)',s))
    res[k]=(n422,lim)
json.dump({'|'.join(k):v for k,v in res.items()},open('/tmp/claude-1000/s/381466899023/scratchpad/pop.json','w')) if False else None
for m in ['ds','gl','gp']:
    for a in (ON,OFF):
        rows=[res[(m,a,t)] for (mm,aa,t) in res if mm==m and aa==a]
        print(m,'ON ' if a==ON else 'OFF','runs with >=1 422:',sum(1 for r in rows if r[0]>0),'/',len(rows),'total 422:',sum(r[0] for r in rows))
