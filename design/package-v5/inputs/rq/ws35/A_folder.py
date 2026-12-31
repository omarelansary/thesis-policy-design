import json,sys
d=json.load(open('/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35/runs.json'))
S,model,agent,task=sys.argv[1:5]
for r in d:
    if r['set']==S and r['model']==model and r['agent']==agent and r['task']==task: print(r['folder'])
