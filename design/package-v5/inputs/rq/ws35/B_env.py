import sys,re,json
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from B_lib import *
def env(model,agent,task,cw=350,ow=220,maxn=60):
    x=D[(model,agent,task)]; d=R+x['folder']+'/'; tag=x['folder'].split('/')[1]
    s=open(d+f'experiments/outputs/{tag}/tasks/{task}/logs/environment_io.md').read()
    blocks=re.split(r'\n### Environment Interaction ',s)[1:]
    out=[f"=== {model} {'ON' if agent==ON else 'OFF'} {task} solved={x['solved']} req={x['requests']} failed={[f[:90] for f in x['failed checks']]}"]
    for b in blocks[:maxn]:
        head,_,rest=b.partition('\n')
        m=re.search(r'```python\n(.*?)\n```\n+```\n?(.*?)\n?```',rest,re.S)
        if not m: out.append(f"[{head}] "+rest[:cw].replace('\n',' ')); continue
        code,res=m.group(1),m.group(2)
        if re.match(r'\s*(try:\s*print\(supervisor__|print\((supervisor|\w+__login))',code): continue
        code=re.sub(r"eyJ[\w\-\.]+",'<tok>',code); res=re.sub(r"eyJ[\w\-\.]+",'<tok>',res)
        out.append(f"[{head}] C: "+code[:cw].replace('\n','⏎')+"\n      R: "+res[:ow].replace('\n',' '))
    return '\n'.join(out)
if __name__=='__main__':
    m,t=sys.argv[1],sys.argv[2]
    cw=int(sys.argv[3]) if len(sys.argv)>3 else 350
    ow=int(sys.argv[4]) if len(sys.argv)>4 else 220
    which=sys.argv[5] if len(sys.argv)>5 else 'both'
    for a in (ON,OFF):
        if which=='both' or (which=='on')==(a==ON): print(env(m,a,t,cw,ow)); print()
