import json,glob,re,collections,statistics as st,sys
R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
d=json.load(open('/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35/runs.json'))
model,agent,S=sys.argv[1],sys.argv[2],sys.argv[3]
rule=re.compile(r'rule \(|phase [12]|pre-?requisite|fus(e|able|ing)|bundle|execution-decision|argument ready|environment state ready|observation policy|equivalent-bundle|verify (its|the) spec|spec-verif|cited',re.I)
tot=collections.Counter(); nruns=0
per=[]
folders=sorted(set(r['folder'] for r in d if r['set']==S and r['model']==model and r['agent']==agent))
for f in folders:
  for p in glob.glob(R+f+'/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl'):
    task=p.split('/tasks/')[1].split('/')[0]
    chars=0;rchars=0;cchars=0
    for l in open(p):
        r=json.loads(l)
        # only calls of the main agent
        try: m=r['output']['choices'][0]['message']
        except Exception: continue
        rc=m.get('reasoning_content') or ''
        c=m.get('content') or ''
        paras=[x for x in re.split(r'\n\s*\n|\n(?=[-\d])',rc) if x.strip()]
        for x in paras:
            chars+=len(x)
            if rule.search(x): rchars+=len(x)
        cchars+=len(c)
    per.append((task,chars,rchars,cchars))
tt=sum(x[1] for x in per);rr=sum(x[2] for x in per);cc=sum(x[3] for x in per)
print(model,agent,S,'tasks',len(per),'reasoning chars/task',round(tt/len(per)),'share in rule-mentioning paragraphs',round(rr/max(tt,1),2),'content chars/task',round(cc/len(per)))
shares=[x[2]/x[1] for x in per if x[1]]
print(' per-task share: min %.2f median %.2f max %.2f; tasks with share>0.3: %d'%(min(shares),st.median(shares),max(shares),sum(1 for s in shares if s>0.3)))
