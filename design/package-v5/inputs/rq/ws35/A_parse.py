import json,glob,re,sys,collections
R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
d=json.load(open('/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35/runs.json'))
rx=re.compile(r'ambigu|alternativ(e|ely)|another (reading|parse|interpretation)|two (readings|interpretations)|interpretation|could (mean|refer)|\bor does it\b|\bor maybe\b|natural reading|parse',re.I)
def run(model,agent,S):
    out={}
    sol={r['task']:r['solved'] for r in d if r['set']==S and r['model']==model and r['agent']==agent}
    for f in sorted(set(r['folder'] for r in d if r['set']==S and r['model']==model and r['agent']==agent)):
        for p in glob.glob(R+f+'/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl'):
            t=p.split('/tasks/')[1].split('/')[0]
            first=''
            for i,l in enumerate(open(p),1):
                r=json.loads(l)
                try: m=r['output']['choices'][0]['message']
                except Exception: continue
                first+=(m.get('reasoning_content') or '')+(m.get('content') or '')
                if i>=2: break
            out[t]=bool(rx.search(first))
    return out,sol
if __name__=='__main__':
    for model in sys.argv[1:]:
      for agent in ['ODFuse','version 6']:
        o,sol=run(model,agent,'runs-ws33')
        n=len(o); k=sum(o.values())
        print(model,agent,'tasks with parse/ambiguity wording in first two requests',k,'of',n)
        f=[t for t in o if t in sol and not sol[t]]
        print('   in failed runs:',[(t,o[t]) for t in f])
