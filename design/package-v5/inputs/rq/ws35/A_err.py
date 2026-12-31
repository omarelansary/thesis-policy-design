import sys,re,collections
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from A_feat import steps,d,WRITE
S=sys.argv[1]
for model in ['gp','ds','gl']:
    rows=[r for r in d if r['set']==S and r['model']==model and r['agent']=='ODFuse']
    c=collections.Counter(); tot=collections.Counter()
    for r in rows:
        st=steps(r['folder'],r['task'])
        errs=[(n,o) for n,cd,o in st if 'Execution failed' in o]
        k='exec error in run' if errs else 'no exec error'
        tot[(k,r['solved'])]+=1
        # error followed by a step that is complete_task-only or doesn't rework
        if errs:
            last=errs[-1][0]
            # error in the very last code step(s) before complete?
            later=[(n,cd) for n,cd,o in st if n>last]
            c[('error then moved on to final complete within 1 step' if len(later)<=1 else 'error then >=2 more steps',r['solved'])]+=1
        # unexpected parameter
        if any('Unexpected parameter' in o for n,o in errs): c[('unexpected parameter error',r['solved'])]+=1
    print(model,dict(tot)); print('   ',dict(c))
