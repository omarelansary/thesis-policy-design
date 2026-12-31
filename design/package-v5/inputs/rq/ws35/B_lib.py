import json,collections,os
R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
runs=[x for x in json.load(open('/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35/runs.json')) if x['set']=='runs-ws32']
ON='v5 + programs';OFF='v5 + programs, early choice off'
D={(x['model'],x['agent'],x['task']):x for x in runs}
def load(model,agent,task):
    x=D[(model,agent,task)]; d=R+x['folder']+'/'
    ev=[json.loads(l) for l in open(d+'events.jsonl')]
    ev=[e for e in ev if e['task']==task]
    q=[json.loads(l) for l in open(d+'queries.jsonl')]
    q=[e for e in q if e['task']==task]
    pol=[json.loads(l) for l in open(d+'trace/policy.jsonl')]
    pol=[e for e in pol if e.get('task')==task]
    return x,d,ev,q,pol
CORE=lambda n: n.startswith('supervisor__') or n.endswith('__login') or n=='phone__get_current_date_and_time'
def tools_called(ev):
    return [e['name'] for e in ev if e['type']=='call' and e.get('route')=='run']
def errors(ev):
    return [(e['step'],e['name']) for e in ev if e['type']=='result' and e.get('error')]
def lm(d,run_tag_task):
    pass
def lmcalls(x,task):
    d=R+x['folder']+'/'
    tag=x['folder'].split('/')[1]
    p=d+f'experiments/outputs/{tag}/tasks/{task}/logs/lm_calls.jsonl'
    return [json.loads(l) for l in open(p)]
