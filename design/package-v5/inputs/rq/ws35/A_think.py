import json,sys,glob
R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
folder,task=sys.argv[1],sys.argv[2]; steps=[int(x) for x in sys.argv[3].split(',')]; n=int(sys.argv[4]) if len(sys.argv)>4 else 2500
p=glob.glob(R+folder+'/experiments/outputs/*/tasks/'+task+'/logs/lm_calls.jsonl')[0]
for i,l in enumerate(open(p),1):
    if i not in steps: continue
    r=json.loads(l); m=r['output']['choices'][0]['message']
    rc=m.get('reasoning_content') or ''
    print('=== step',i,'reasoning chars',len(rc),'| content chars',len(m['content'] or ''))
    print('REASONING:',rc[:n])
    print('CONTENT:',(m['content'] or '')[:700])
