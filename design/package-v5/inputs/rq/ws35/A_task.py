import json,glob,sys,re
R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
folder,task=sys.argv[1],sys.argv[2]
p=glob.glob(R+folder+'/experiments/outputs/*/tasks/'+task+'/logs/lm_calls.jsonl')[0]
r=json.loads(open(p).readline())
txt=' '.join(m['content'] if isinstance(m['content'],str) else str(m['content']) for m in r['input']['messages'])
ms=re.findall(r'Task: (.*)',txt)
print(ms[-1][:400])
