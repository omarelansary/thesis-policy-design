import sys,re,glob,json
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from A_feat import steps,d
S,model,agent=sys.argv[1:4]
n=int(sys.argv[4]); cl=int(sys.argv[5]); ol=int(sys.argv[6])
for t in sys.argv[7:]:
    r=[x for x in d if x['set']==S and x['model']==model and x['agent']==agent and x['task']==t][0]
    st=steps(r['folder'],t)
    print('#####',t,'steps',len(st),'solved',r['solved'])
    for num,c,o in st[-n:]:
        c=re.sub(r'\n\s*#.*','',c); c=re.sub(r'\n\s*\n','\n',c)
        print('--',num,c[:cl].replace('\n','\n   ')); print('  =>',o.strip()[:ol].replace('\n',' '))
