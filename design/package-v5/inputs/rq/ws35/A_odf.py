import sys,re,glob,json
R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
d=json.load(open('/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35/runs.json'))
S,model,agent,task=sys.argv[1:5]; from_step=int(sys.argv[5]); cl=int(sys.argv[6]); ol=int(sys.argv[7])
f=[r['folder'] for r in d if r['set']==S and r['model']==model and r['agent']==agent and r['task']==task][0]
p=glob.glob(R+f+'/experiments/outputs/*/tasks/'+task+'/logs/environment_io.md')[0]
t=open(p).read()
parts=re.split(r'### Environment Interaction (\d+)\n-+\n',t)
# task text
q=json.loads(open(glob.glob(R+f+'/experiments/outputs/*/tasks/'+task+'/logs/lm_calls.jsonl')[0]).readline())['input']['messages']
txt=' '.join(m['content'] if isinstance(m['content'],str) else '' for m in q)
m=re.findall(r'(?:Task:|actual task:)\s*(?:My name.*?\n)?(?:Task: )?(.*)',txt)
print('#####',task,agent,'folder',f)
ts=re.findall(r'Task: (.*)',txt)
print('TASK:',(ts[-1] if ts else q[-1]['content'][-300:])[:300])
for i in range(1,len(parts),2):
    if int(parts[i])<from_step: continue
    body=parts[i+1]
    mm=re.match(r'\s*```python\n(.*?)\n```\n(.*)',body,re.S)
    code,out=(mm.group(1),mm.group(2)) if mm else (body,'')
    code=re.sub(r'\n\s*#.*','',code)
    print('--- step',parts[i]); print(code[:cl]); print('=>',out.strip()[:ol].replace('\n',' '))
