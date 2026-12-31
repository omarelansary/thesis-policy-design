import sys,re,json,collections
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from A_feat import steps,d
S=sys.argv[1]
pat=re.compile(r"\[['\"]success['\"]\]|['\"]success['\"] in |\.get\(['\"]success['\"]")
for model in ['gp','ds','gl']:
  for agent in ['ODFuse','version 6']:
    n=0;ns=0;nf=0;tot=0;ex=[]
    for r in d:
        if r['set']==S and r['model']==model and r['agent']==agent:
            tot+=1
            code='\n'.join(c for _,c,_ in steps(r['folder'],r['task'])) if agent=='ODFuse' else ''
            if agent!='ODFuse':
                import glob
                R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
                p=glob.glob(R+r['folder']+'/experiments/outputs/*/tasks/'+r['task']+'/logs/lm_calls.jsonl')[0]
                code=''
                for l in open(p):
                    m=json.loads(l)['output']['choices'][0]['message']
                    code+=' '.join(x['function']['arguments'] for x in (m.get('tool_calls') or []))
                code=code.replace('\\"','"')
            if pat.search(code):
                n+=1; ns+=r['solved']; ex.append(r['task'])
    print(model,agent,'runs using a "success" wrapper key:',n,'of',tot,'solved among them',ns)
