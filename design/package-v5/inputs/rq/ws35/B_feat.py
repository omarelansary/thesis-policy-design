import sys,json,collections,re
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from B_lib import *
def feat(model,agent,task):
    x,d,ev,q,pol=load(model,agent,task)
    cs=[json.loads(l) for l in open(d+'trace/calls.jsonl')]; cs=[c for c in cs if c['task']==task and c['status']=='ok']
    rows=lmcalls(x,task)
    f={}
    f['req']=len(cs)
    f['textonly']=sum(1 for c in cs if not c['tool_calls'])
    tf=0
    for r in rows:
        m=r['output']['choices'][0]['message']
        c=(m.get('content') or '')
        if ('<invoke' in c or '<function_calls' in c or 'tool_call' in c.lower()) and not m.get('tool_calls'): tf+=1
    f['textform']=tf
    names=[n for c in cs for n in c['tool_calls']]
    cnt=collections.Counter(names)
    f['date']=cnt['phone__get_current_date_and_time']
    f['wrapper']=cnt['tools__call']; f['program']=cnt['tools__program']; f['search']=cnt['tools__search']
    called=[e['name'] for e in ev if e['type']=='call' and e.get('route')=='run']
    errs=[e['name'] for e in ev if e['type']=='result' and e.get('error')]
    f['called']=collections.Counter(called)
    f['errnames']=collections.Counter(errs)
    f['ret']=set(t for qq in q for s in qq['searches'] for t in s['returned'])
    f['queries']=[(s['query'],s['returned']) for qq in q for s in qq['searches']]
    f['declared']=[t for p in pol if p['kind']=='exposure' for t in (p.get('declared') or [])]
    f['x']=x
    return f
def noncore(names): return {n for n in names if not CORE(n) and not n.startswith('tools__')}
