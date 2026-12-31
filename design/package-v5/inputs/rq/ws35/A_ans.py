import json,glob,sys,re
R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
d=json.load(open('/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35/runs.json'))
S,model=sys.argv[1],sys.argv[2]
for t in sys.argv[3:]:
    for agent in ['ODFuse','version 6']:
        for r in d:
            if r['set']==S and r['model']==model and r['agent']==agent and r['task']==t:
                p=glob.glob(R+r['folder']+'/experiments/outputs/*/tasks/'+t+'/logs/lm_calls.jsonl')[0]
                lines=[json.loads(l) for l in open(p)]
                last=lines[-1]['output']['choices'][0]['message']
                txt=(last.get('content') or '')
                tcs=[x['function']['arguments'] for x in (last.get('tool_calls') or [])]
                # find complete_task answer
                allc=' '.join((json.loads(json.dumps(l['output']['choices'][0]['message'].get('content') or ''))+' '.join(x['function']['arguments'] for x in (l['output']['choices'][0]['message'].get('tool_calls') or []))) for l in lines)
                ms=re.findall(r'complete_task\(([^)]*)\)',allc)+re.findall(r'"name": "supervisor__complete_task", "arguments": (\{[^}]*\})',allc)
                print(t,agent[:3],'solved',r['solved'],'req',r['requests'],'answer-call:',ms[-1:] )
