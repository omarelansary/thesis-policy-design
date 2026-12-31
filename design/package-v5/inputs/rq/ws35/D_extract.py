"""Letter D: per-run step classification for Executor (ws28), version 6 (ws31), code-only (ws24), practice tasks.
Reads lm_calls.jsonl of practice runs only. Output: JSON in the given path (default scratchpad)."""
import json, glob, re, sys, collections
ROOT='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
rows=json.load(open('/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35/runs.json'))
sel=[r for r in rows if (r['set'],r['agent']) in {('runs-ws24','code-only'),('runs-ws28','Executor'),('runs-ws31','version 6')}]
APP=re.compile(r'tools\.([a-z_]+)\.org\.main\.([a-z_0-9]+)')
CAP=re.compile(r'apis\.([a-z_]+)\.([a-z_0-9]+)\(')
def lm_path(r):
    p=glob.glob(ROOT+r['folder']+'/experiments/outputs/*/tasks/%s/logs/lm_calls.jsonl'%r['task'])
    return p[0] if p else None
out=[]
for r in sel:
    p=lm_path(r)
    rec={k:r[k] for k in ('set','model','agent','task','solved','bill','parts','requests','output tokens','of these thinking','ended','failed checks','folder')}
    steps=[]
    if p:
        for l in open(p):
            x=json.loads(l)
            msg=x['output']['choices'][0]['message']
            u=x['output'].get('usage',{})
            st={'comp':u.get('completion_tokens'),'think':(u.get('completion_tokens_details') or {}).get('reasoning_tokens'),'finish':x['output']['choices'][0].get('finish_reason')}
            tcs=msg.get('tool_calls') or []
            items=[]
            if r['agent']=='Executor':
                for tc in tcs:
                    nm=tc['function']['name']; a=tc['function']['arguments']
                    try: code=json.loads(a).get('code','') if nm=='executor__execute' else a
                    except Exception: code=a
                    cls=[]
                    if nm=='executor__search' or 'tools.search(' in code: cls.append('search')
                    if 'tools.describe' in code: cls.append('describe')
                    if nm=='executor__skills': cls.append('skills')
                    if nm=='executor__resume': cls.append('resume')
                    app=APP.findall(code)
                    if app: cls.append('app')
                    if any(n.endswith('complete_task') for _,n in app): cls.append('complete')
                    if not cls: cls.append('compute')
                    items.append({'name':nm,'cls':cls,'apps':[n for _,n in app],'len':len(code),'code':code[:4000]})
            elif r['agent']=='version 6':
                for tc in tcs:
                    nm=tc['function']['name']; a=tc['function']['arguments']
                    try: j=json.loads(a)
                    except Exception: j={}
                    cls=[nm.replace('tools__','')]
                    if nm=='tools__call' and str(j.get('name','')).endswith('complete_task'): cls.append('complete')
                    code=j.get('code','') if nm=='tools__program' else ''
                    items.append({'name':nm,'cls':cls,'inner':j.get('name'),'len':len(a),'code':code[:4000],'q':j.get('query')})
            else:
                txt=msg.get('content') or ''
                blocks=re.findall(r'```python\n(.*?)```',txt,re.S)
                code='\n'.join(blocks)
                cls=[]
                docs=[m for m in CAP.findall(code) if m[0]=='api_docs']
                app=[m for m in CAP.findall(code) if m[0]!='api_docs']
                if docs: cls.append('docs')
                if app: cls.append('app')
                if any(m[1]=='complete_task' for m in app): cls.append('complete')
                if not cls: cls.append('compute' if blocks else 'text')
                items.append({'name':'code','cls':cls,'apps':[m[0]+'.'+m[1] for m in app],'docs':[m[1] for m in docs],'len':len(code),'nblocks':len(blocks),'code':code[:4000],'text':txt[:200] if not blocks else ''})
            st['items']=items
            steps.append(st)
    rec['steps']=steps
    out.append(rec)
json.dump(out,open(sys.argv[1] if len(sys.argv)>1 else '/tmp/claude-1000/s/381466899023/scratchpad/D_steps.json','w'))
print(len(out), sum(1 for o in out if not o['steps']))
