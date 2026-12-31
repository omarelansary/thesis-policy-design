import json,glob,re,collections,sys
R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
d=json.load(open('/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35/runs.json'))
model,agent,S=sys.argv[1],sys.argv[2],sys.argv[3]
cats=[('rule/spec-bookkeeping',re.compile(r'rule \(|phase [12]|pre-?requisite|fus(e|able|ing|ed)|bundle|execution-decision|argument ready|environment state ready|observation policy|verify (its|the) spec|spec-verif|cited|promote',re.I)),
('ambiguity/alternatives',re.compile(r'ambig|assum|interpret|alternativ|option|hmm|wait|but |however|unclear|could mean|might|natural reading|safer|risk|edge case|caveat',re.I)),
('schema/doc recitation',re.compile(r'schema|parameter|field|`[a-z_]+`|returns?|response',re.I)),
('code drafting',re.compile(r'while true|for |page_index|\[|=|print\(',re.I))]
tot=collections.Counter();n=0
folders=sorted(set(r['folder'] for r in d if r['set']==S and r['model']==model and r['agent']==agent))
for f in folders:
  for p in glob.glob(R+f+'/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl'):
    for l in open(p):
        r=json.loads(l)
        try: m=r['output']['choices'][0]['message']
        except Exception: continue
        rc=m.get('reasoning_content') or ''
        for x in [x for x in re.split(r'\n\s*\n|\n(?=[-\d])',rc) if x.strip()]:
            for name,rx in cats:
                if rx.search(x): tot[name]+=len(x); break
            else: tot['other']+=len(x)
T=sum(tot.values())
print(model,agent,S,{k:round(v/T,2) for k,v in tot.most_common()},'total chars',T)
