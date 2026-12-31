import sys,re,glob,json
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from A_feat import steps,d
S,model,agent=sys.argv[1:4]
for t in sys.argv[4:]:
    r=[x for x in d if x['set']==S and x['model']==model and x['agent']==agent and x['task']==t][0]
    st=steps(r['folder'],t)
    errs=[(n,re.sub(r'\s+',' ',o.split('Exception:')[-1])[:130]) for n,c,o in st if 'Execution failed' in o]
    ass=re.findall(r'#[^\n]*(?:assum|guess|likely|probably)[^\n]*',' \n'.join(c for _,c,_ in st),re.I)
    nopr=[n for n,c,o in st if re.search(r'create_|like_|send_|update_|delete_|remove_|add_|follow_|download_|rename|move_',c) and 'print(' not in c]
    print('##',t,'steps',len(st),'errors',errs[:3],'| assume:',[a[:80] for a in ass[:2]],'| action steps w/o print:',nopr)
