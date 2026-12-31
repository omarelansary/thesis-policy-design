import sys,json,collections
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from B_lib import *
def summarize(model,agent,task,full=False):
    x,d,ev,q,pol=load(model,agent,task)
    out=[]
    out.append(f"## {model} {'ON ' if agent==ON else 'OFF'} {task} solved={x['solved']} end={x['ended']} req={x['requests']} bill={x['bill']} srch={x['counts']['searches']} err={x['counts']['errors']}")
    for p in pol:
        if p['kind']=='exposure' and p.get('declared') is not None and agent==ON: out.append(f"  declared({p.get('why','')[:30]}): {[t for t in p['declared']]}")
        if p['kind']=='check': out.append(f"  check {p['alarm']} step {p['step']} predicted={p.get('predicted')} added={p.get('added')}")
    # per step
    steps=collections.OrderedDict()
    for e in ev:
        steps.setdefault(e['step'],[]).append(e)
    qi=0; lines=[]
    for s,es in steps.items():
        parts=[]
        for e in es:
            if e['type']=='call' and e.get('route')=='search':
                qq=q[0]['searches'][qi] if q and qi<len(q[0]['searches']) else None; qi+=1
                parts.append('SEARCH "%s" -> %s'%(qq['query'][:60],','.join(t.replace('__','.') for t in qq['returned'][:6])) if qq else 'SEARCH?')
            elif e['type']=='call': parts.append(e['name'].replace('__','.')+('' if True else ''))
            elif e['type']=='result' and e.get('error'): parts.append('!ERR '+e['name'])
        lines.append((s,' | '.join(parts)))
    # compress consecutive identical
    prev=None;cnt=0;start=None
    comp=[]
    for s,l in lines:
        if l==prev: cnt+=1
        else:
            if prev is not None: comp.append((start,cnt,prev))
            prev=l;cnt=1;start=s
    if prev is not None: comp.append((start,cnt,prev))
    for s,c,l in comp: out.append(f"  s{s}{'x%d'%c if c>1 else ''}: {l[:330]}")
    return '\n'.join(out)
if __name__=='__main__':
    m,t=sys.argv[1],sys.argv[2]
    for a in (ON,OFF): print(summarize(m,a,t)); print()
