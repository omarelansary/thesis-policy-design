import sys,re,json,collections
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from B_lib import *
TOOL=re.compile(r'(?<![\\\w])([a-z_]+__[a-z_]+)\b')
def blocks(model,agent,task):
    x=D[(model,agent,task)]; d=R+x['folder']+'/'; tag=x['folder'].split('/')[1]
    s=open(d+f'experiments/outputs/{tag}/tasks/{task}/logs/environment_io.md').read()
    out=[]
    for b in re.split(r'\n### Environment Interaction ',s)[1:]:
        head,_,rest=b.partition('\n')
        m=re.search(r'```python\n(.*?)\n```\n+```\n?(.*?)\n?```',rest,re.S)
        out.append((head,m.group(1),m.group(2)) if m else (head,'',rest))
    return out
def digest(model,agent,task):
    x,d,ev,q,pol=load(model,agent,task)
    bl=blocks(model,agent,task)
    used=collections.OrderedDict()
    shown=set(); 
    for h,c,r in bl:
        if c.startswith("print('") and 'best matches' in c[:60] or 'best matches' in r[:60]:
            for t in TOOL.findall(r): shown.add(t)
        elif c.startswith("print('[{\"function\""):
            for t in TOOL.findall(r): shown.add(t)
        if c.startswith("print('") and ('best matches' in c[:80] or c.startswith("print('[{")): continue
        for t in TOOL.findall(c):
            if not CORE(t) and not t.startswith('tools__'): used.setdefault(t,0); used[t]+=1
    declared=set(t for p in pol if p['kind']=='exposure' for t in (p.get('declared') or []))
    ret=set(t for qq in q for s in qq['searches'] for t in s['returned'])
    avail=declared|ret|shown
    unseen=[t for t in used if t not in avail]
    errs=[(h,r[:130].replace('\n',' ')) for h,c,r in bl if re.search(r'Execution failed|Exception|not defined|No function calls|Error|error',r[:300])]
    return dict(x=x,used=used,declared=declared,ret=ret,shown=shown,unseen=unseen,errs=errs,bl=bl,q=q,declared_list=[t for p in pol if p['kind']=='exposure' for t in (p.get('declared') or [])])
def line(model,agent,task):
    g=digest(model,agent,task); x=g['x']
    s=f"{'ON ' if agent==ON else 'OFF'} solved={x['solved']} end={x['ended']} req={x['requests']} srch={x['counts']['searches']} prog={x['counts'].get('programs')} err={x['counts']['errors']}\n"
    if agent==ON: s+=f"   declared: {','.join(t.replace('__','.') for t in g['declared_list'])}\n"
    s+=f"   used: {', '.join(t.replace('__','.')+('' if v==1 else 'x%d'%v) for t,v in g['used'].items())}\n"
    qs=[(sq['query'][:45],len(sq['returned'])) for qq in g['q'] for sq in qq['searches']]
    if qs: s+=f"   queries: {qs}\n"
    if g['unseen']: s+=f"   UNSEEN-used: {[t.replace('__','.') for t in g['unseen']]}\n"
    if g['errs']: s+=f"   errs({len(g['errs'])}): "+' || '.join(f"[{h}] {r[:95]}" for h,r in g['errs'][:3])+"\n"
    if not x['solved']: s+=f"   FAILED: {[f[:70] for f in x['failed checks']][:3]}\n"
    return s
if __name__=='__main__':
    m=sys.argv[1]
    for t in sys.argv[2:]:
        print('###',m,t); print(line(m,ON,t)+line(m,OFF,t))
