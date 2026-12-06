import json,glob,os,collections
R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/runs-scads/'
I='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/'
def rows(tag):
    if not os.path.exists(R+tag+"/trace/calls.jsonl"): return []
    out=[]
    with open(R+tag+'/trace/calls.jsonl') as f:
        for l in f:
            l=l.strip()
            if l: out.append(json.loads(l))
    return out
def stats(tag): return json.load(open(R+tag+'/stats.json'))
def ev(tag):
    try: return json.load(open(R+tag+'/evaluation.json'))['individual']
    except Exception as e: return None
def tags(design,p):
    # folders of design/pass incl. reruns
    pre={'h':'h%d-ds-h-c','a1':'d%d-ds-a1-c','k0':'d%d-ds-k0-c','ps':'d%d-ds-ps-c','ca':'d%d-ds-ca-c'}[design]%p
    return sorted(d for d in os.listdir(R) if d.startswith(pre) and d[len(pre):len(pre)+1].isdigit() )
def load(design,p,verbose=False):
    """returns dict task-> dict(rows,success,searches,terminated,exc,tag)"""
    res={}
    dup=[]
    for t in tags(design,p):
        s=stats(t); e=ev(t); r=rows(t)
        byt=collections.defaultdict(list)
        for x in r: byt[x['task']].append(x)
        for task,v in s['tasks'].items():
            exc=v.get('exception')
            if exc not in (None,'TaskCap'):
                if verbose: print('excluded',t,task,exc)
                continue
            if task in res: dup.append((task,t,res[task]['tag']))
            res[task]=dict(rows=byt.get(task,[]),success=(e or {}).get(task,{}).get('success') if e else None,
                has_eval=bool(e) and task in e,searches=v.get('searches'),term=v.get('terminated'),exc=exc,tag=t,calls=v.get('calls'))
    return res,dup
