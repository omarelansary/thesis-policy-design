import sys,json
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from B_lib import *
def code(n):
    if n=='tools__search': return 'S'
    if n=='tools__call': return 'C'
    if n=='tools__program': return 'P'
    if n=='phone__get_current_date_and_time': return 'D'
    if n.endswith('__login'): return 'L'
    if n=='supervisor__complete_task': return 'Z'
    if n.startswith('supervisor__'): return 's'
    return 'X'
def seq(model,agent,task):
    x=D[(model,agent,task)]; d=R+x['folder']+'/'
    cs=[json.loads(l) for l in open(d+'trace/calls.jsonl')]; cs=[c for c in cs if c['task']==task and c['status']=='ok']
    out=[]
    for c in cs:
        if not c['tool_calls']: out.append('T'); continue
        ks=''.join(sorted(set(code(n) for n in c['tool_calls'])))
        out.append('['+ks+']' if len(ks)>1 else ks)
    s=''.join(out)
    # run length compress
    import itertools
    r=[];
    toks=[]
    i=0
    while i<len(s):
        if s[i]=='[':
            j=s.index(']',i); toks.append(s[i:j+1]); i=j+1
        else: toks.append(s[i]); i+=1
    return ' '.join(f"{k}{'*%d'%len(list(g)) if len(list(g2:=[]))==0 and False else ''}" for k,g in itertools.groupby(toks)) if False else ' '.join(k+('*%d'%n if n>1 else '') for k,n in [(k,len(list(g))) for k,g in itertools.groupby(toks)])
if __name__=='__main__':
    m=sys.argv[1]
    for t in sys.argv[2:]:
        print(m,t,'ON ',D[(m,ON,t)]['solved'],seq(m,ON,t)); print(m,t,'OFF',D[(m,OFF,t)]['solved'],seq(m,OFF,t))
