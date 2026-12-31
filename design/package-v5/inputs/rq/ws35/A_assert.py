import sys,glob,re,json
R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
d=json.load(open('/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35/runs.json'))
S,model,agent=sys.argv[1:4]
for t in sys.argv[4:]:
    f=[r['folder'] for r in d if r['set']==S and r['model']==model and r['agent']==agent and r['task']==t][0]
    p=glob.glob(R+f+'/experiments/outputs/*/tasks/'+t+'/evaluation/report.md')[0]
    txt=open(p).read(); i=txt.find('Fails')
    # keep AssertionError blocks
    blocks=re.findall(r'AssertionError:(.*?)(?=\n>> |\Z)',txt[i:],re.S)
    ts=re.findall(r'Task: (.*)',' '.join(m['content'] if isinstance(m['content'],str) else '' for m in json.loads(open(glob.glob(R+f+'/experiments/outputs/*/tasks/'+t+'/logs/lm_calls.jsonl')[0]).readline())['input']['messages']))
    print('##',t,'|',(ts[-1] if ts else '')[:200])
    for b in blocks[:2]: print('   ',re.sub(r'\s+',' ',b)[:330])
