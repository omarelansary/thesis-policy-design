import sys,collections,json
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from A_final import *
S=sys.argv[1]
rows=[r for r in d if r['set']==S and r['agent'] in('ODFuse','version 6')]
fa={}
for r in rows: fa[(r['model'],r['agent'],r['task'])]=final_answer(r['folder'],r['task'])
ans_tasks=set(r['task'] for r in rows if r['solved'] and fa[(r['model'],r['agent'],r['task'])] not in('NOANSWER','nocall','nofile'))
print('answer tasks (a solved run gave an answer):',len(ans_tasks),sorted(ans_tasks)[:50])
json.dump(sorted(ans_tasks),open('/tmp/claude-1000/s/381466899023/scratchpad/ans_tasks.json','w'))
for model in ['ds','gl','gp']:
  for ag in ['ODFuse','version 6']:
    c=collections.Counter()
    for r in rows:
        if r['model']!=model or r['agent']!=ag or r['task'] not in ans_tasks: continue
        x=fa[(model,ag,r['task'])]
        c[('noanswer' if x in('NOANSWER','nocall','nofile') else 'answer','solved' if r['solved'] else 'failed')]+=1
    # non-answer tasks: gave an answer anyway?
    c2=collections.Counter()
    for r in rows:
        if r['model']!=model or r['agent']!=ag or r['task'] in ans_tasks: continue
        x=fa[(model,ag,r['task'])]
        c2[('answered' if x not in('NOANSWER','nocall','nofile') else 'none','solved' if r['solved'] else 'failed')]+=1
    print(model,ag,'ANSWER tasks:',dict(c),'| ACTION tasks:',dict(c2))
