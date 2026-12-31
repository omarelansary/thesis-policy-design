import glob,json,collections,sys
R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
d=json.load(open('/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35/runs.json'))
def final_answer(folder,task):
    p=glob.glob(R+folder+'/experiments/outputs/*/tasks/'+task+'/logs/api_calls.jsonl')
    if not p: return 'nofile'
    last=None
    for l in open(p[0]):
        r=json.loads(l)
        if r['method']=='post' and r['url'].startswith('/supervisor/message') or 'complete' in r['url']:
            last=r
    if last is None: return 'nocall'
    a=last['data'].get('answer') if isinstance(last['data'],dict) else None
    return a if a is not None else 'NOANSWER'
def answer_task(folder,task):
    ev=json.load(open(R+folder+'/evaluation.json'))['individual'].get(task,{})
    reqs=[x['requirement'] for x in ev.get('passes',[])+ev.get('failures',[])]
    return any('answers match' in x for x in reqs)
if __name__=='__main__':
    model=sys.argv[1]; S=sys.argv[2]
    ans_tasks=set()
    rows=[r for r in d if r['set']==S and r['model']==model and r['agent'] in('ODFuse','version 6')]
    for r in rows:
        if answer_task(r['folder'],r['task']): ans_tasks.add(r['task'])
    print('answer tasks',len(ans_tasks))
    for ag in ['ODFuse','version 6']:
        c=collections.Counter()
        for r in rows:
            if r['agent']!=ag or r['task'] not in ans_tasks: continue
            fa=final_answer(r['folder'],r['task'])
            c[('noanswer' if fa in('NOANSWER','nocall') else 'answer', 'solved' if r['solved'] else 'failed')]+=1
        print(ag,dict(c))
    ac=[r['task'] for r in rows if r['agent']=='ODFuse' and r['task'] in ans_tasks and final_answer(r['folder'],r['task']) in ('NOANSWER','nocall') ]
    print('ODF no answer on answer tasks:',sorted(ac))
