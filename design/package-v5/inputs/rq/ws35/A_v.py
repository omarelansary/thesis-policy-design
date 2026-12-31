import json,glob,sys
R='/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/'
folder,task=sys.argv[1],sys.argv[2]
n=int(sys.argv[3]) if len(sys.argv)>3 else 300
p=glob.glob(R+folder+'/experiments/outputs/*/tasks/'+task+'/logs/lm_calls.jsonl')[0]
lines=[json.loads(l) for l in open(p)]
for i,r in enumerate(lines,1):
    m=r['output']['choices'][0]['message']
    tc=m.get('tool_calls') or []
    print(i,'R:',(m.get('reasoning_content') or '')[:n].replace('\n',' '),'| C:',(m.get('content') or '')[:n].replace('\n',' '))
    for x in tc: print('    TC',x['function']['arguments'][:n].replace('\n',' '))
    # tool results = messages appended after this call in next input
    if i<len(lines):
        nm=lines[i]['input']['messages']
        # tail messages that are role tool
        tails=[]
        for mm in reversed(nm):
            if mm['role']=='tool': tails.append(mm)
            else: break
        for mm in reversed(tails): print('    RES',str(mm['content'])[:n].replace('\n',' '))
