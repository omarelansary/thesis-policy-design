import sys,json,statistics as st,collections
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from B_lib import *
tasks=sorted({k[2] for k in D})
for m in ['ds','gl','gp']:
    diffs=[(D[(m,ON,t)]['bill']-D[(m,OFF,t)]['bill'],t) for t in tasks]
    ds=[d for d,_ in diffs]
    cheaper=sum(1 for d in ds if d<0)
    s=sorted(diffs)
    print(m,'ON cheaper in',cheaper,'/108; median diff %.1f; sum diff %.0f'%(st.median(ds),sum(ds)),'| top5 cheaper-ON sum %.0f, top5 dearer-ON sum %.0f'%(sum(d for d,_ in s[:5]),sum(d for d,_ in s[-5:])))
    # both solved subset
    both=[t for t in tasks if D[(m,ON,t)]['solved'] and D[(m,OFF,t)]['solved']]
    a=sum(D[(m,ON,t)]['bill'] for t in both)/len(both); b=sum(D[(m,OFF,t)]['bill'] for t in both)/len(both)
    bx=[t for t in both if t!='6ea6792_2']
    a2=sum(D[(m,ON,t)]['bill'] for t in bx)/len(bx); b2=sum(D[(m,OFF,t)]['bill'] for t in bx)/len(bx)
    print('   solved by both n=%d: ON %.1f OFF %.1f (excl 6ea6792_2 n=%d: ON %.1f OFF %.1f)'%(len(both),a,b,len(bx),a2,b2))
    # paid predictions
    pp=[D[(m,ON,t)]['parts'][0] for t in tasks]; paid=[p for p in pp if p>0]
    first=[D[(m,ON,t)]['parts'][0] for t in tasks if t.endswith('_1')]; later=[D[(m,ON,t)]['parts'][0] for t in tasks if not t.endswith('_1')]
    print('   prediction paid in %d/108 tasks (first %d/36, later %d/72); mean paid cost %.1f; mean prediction text %.0f'%(len(paid),sum(1 for p in first if p>0),sum(1 for p in later if p>0),sum(paid)/len(paid), sum(D[(m,ON,t)]['counts'].get('prediction text',0) for t in tasks)/len(tasks)))
    # failure bills
    fail_off=[D[(m,OFF,t)]['bill'] for t in tasks if not D[(m,OFF,t)]['solved']]
    print('   OFF failed runs: n=%d mean bill %.1f  | ON failed n=%d mean %.1f'%(len(fail_off),sum(fail_off)/max(1,len(fail_off)),sum(1 for t in tasks if not D[(m,ON,t)]['solved']),sum(D[(m,ON,t)]['bill'] for t in tasks if not D[(m,ON,t)]['solved'])/max(1,sum(1 for t in tasks if not D[(m,ON,t)]['solved']))))
    # bill vs searches within OFF: mean bill by searches count (solved only)
    by=collections.defaultdict(list)
    for t in tasks:
        x=D[(m,OFF,t)]
        if x['solved'] and t!='6ea6792_2': by[min(x['counts']['searches'],4)].append(x['bill'])
    print('   OFF solved bill by #searches:',{k:(len(v),round(sum(v)/len(v),1)) for k,v in sorted(by.items())})
    by=collections.defaultdict(list)
    for t in tasks:
        x=D[(m,ON,t)]
        if x['solved']: by[min(x['counts']['searches'],4)].append(x['bill'])
    print('   ON  solved bill by #searches:',{k:(len(v),round(sum(v)/len(v),1)) for k,v in sorted(by.items())})
