import sys,re,collections,json
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from A_feat import steps,d
S=sys.argv[1]
out=collections.defaultdict(list)
for model in ['gp','ds','gl']:
    rows=[r for r in d if r['set']==S and r['model']==model and r['agent']=='ODFuse']
    c=collections.Counter()
    for r in rows:
        st=steps(r['folder'],r['task'])
        if len(st)<2: continue
        # find complete step: last step containing complete_task
        idx=[i for i,(n,cd,o) in enumerate(st) if 'complete_task' in cd]
        if not idx: c['no complete step']+=1; continue
        i=idx[-1]
        prev_err = i>=1 and 'Execution failed' in st[i-1][2]
        # complete bundled with other API calls in same step
        bundled=bool(re.search(r'apis\.(?!supervisor)(?!api_docs)\w+\.\w+\(',st[i][1]))
        # code in complete step references a variable defined in failed prior step? skip
        c[('prev step failed' if prev_err else 'prev step ok','bundled' if bundled else 'complete alone','solved' if r['solved'] else 'failed')]+=1
        if prev_err: out[model].append((r['task'],r['solved']))
    print(model,sorted(c.items(),key=lambda x:str(x)))
json.dump(out,open('/tmp/claude-1000/s/381466899023/scratchpad/prevfail.json','w'))
