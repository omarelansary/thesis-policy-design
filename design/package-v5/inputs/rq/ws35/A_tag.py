import sys,re,json,collections
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from A_feat import steps,d
from A_final import final_answer
from A_cls import classify
S='runs-ws33'
succ=re.compile(r"\[['\"]success['\"]\]|['\"]success['\"] in |\.get\(['\"]success['\"]")
clock=re.compile(r'datetime\.(datetime\.)?(now|today)|date\.today|time\.time\(\)')
ans=set(json.load(open('/tmp/claude-1000/s/381466899023/scratchpad/ans_tasks.json')))
V={r['task']:r for r in d if r['set']==S and r['model']=='gp' and r['agent']=='version 6'}
rows=[r for r in d if r['set']==S and r['model']=='gp' and r['agent']=='ODFuse']
res={}
for r in rows:
    st=steps(r['folder'],r['task']); code='\n'.join(c for _,c,_ in st)
    tags=[]
    if succ.search(code): tags.append('S')
    if clock.search(code) and 'get_current_date_and_time' not in code: tags.append('C')
    idx=[i for i,(n,cd,o) in enumerate(st) if 'complete_task' in cd]
    if idx and idx[-1]>=1 and 'Execution failed' in st[idx[-1]-1][2]: tags.append('P')
    if r['task'] in ans and final_answer(r['folder'],r['task']) in('NOANSWER','nocall'): tags.append('N')
    res[r['task']]=dict(tags=tags,solved=r['solved'],cls=classify(r['folder'],r['task']) if not r['solved'] else '',vs=V[r['task']]['solved'])
json.dump(res,open('/tmp/claude-1000/s/381466899023/scratchpad/gp_tags.json','w'))
fails=[t for t,x in res.items() if not x['solved']]
c=collections.Counter()
for t in fails:
    c[''.join(res[t]['tags']) or '-']+=1
print('failed ODF gp:',len(fails),dict(c))
print('untagged failures:',sorted(t for t in fails if not res[t]['tags']))
print('only-V among tagged S/C/P/N:',{k:[t for t in fails if k in res[t]['tags'] and res[t]['vs']] for k in 'SCPN'})
# tag rates among solved
ok=[t for t,x in res.items() if x['solved']]
print('solved ODF with tags',collections.Counter(''.join(res[t]['tags']) or '-' for t in ok))
